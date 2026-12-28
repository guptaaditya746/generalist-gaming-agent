"""A learned rival to the fingerprint: a small network that points at the dot that obeys the keys. Needs torch.

It sees what the hand-written rule sees: the speed of every dot and our keys. It learns only from made-up worlds,
which are simulated on the GPU, thousands at a time, with random rules.
"""
import torch
from torch import nn

from gaming_agent.fingerprint import FRAMES_PER_KEY, all_patterns
from gaming_agent.world import HEIGHT, WIDTH

PRESSES = 8
FRAMES = PRESSES * FRAMES_PER_KEY
MOST_DOTS = 31


def simulate(place, drift, steer, coast):
    """The same physics as world.play, for many worlds at once. place, drift: (worlds, dots, 2). steer: (worlds, frames, dots)."""
    speed, path = torch.zeros_like(place[..., 0]), [place]
    size, drift = place.new_tensor([WIDTH, HEIGHT]), drift.clone()
    for t in range(steer.shape[1]):
        speed = coast * speed + steer[:, t]
        moved = place + drift + torch.stack([speed, torch.zeros_like(speed)], -1)
        out = (moved < 5) | (moved > size - 5)
        drift = torch.where(out, -drift, drift)
        speed = torch.where(out[..., 0], -speed, speed)
        place = torch.minimum(moved.clamp(min=5), size - 5)
        path.append(place)
    return torch.stack(path, 1)


def random_worlds(n, longest_delay, device, generator):
    """n made-up worlds with random rules. Returns paths (n, frames + 1, dots, 2), which dots exist, keys, and the right answer."""
    def draw(low, high, *shape):
        return low + (high - low) * torch.rand(*shape, device=device, generator=generator)

    def whole(low, high, *shape):            # whole numbers from low to high
        return torch.randint(low, high + 1, shape, device=device, generator=generator)

    dots = whole(4, MOST_DOTS, n, 1)
    exists = torch.arange(MOST_DOTS, device=device) < dots
    patterns = torch.as_tensor(all_patterns(PRESSES), device=device, dtype=torch.float32)
    keys = patterns[whole(0, len(patterns) - 1, n)]
    pressed = keys.repeat_interleave(FRAMES_PER_KEY, 1)

    # other dots change direction every 4 to 8 frames
    ends = whole(4, 8, n, 8, MOST_DOTS).cumsum(1)
    part = (torch.arange(FRAMES, device=device)[None, :, None, None] >= ends[:, None]).sum(2)
    steer = draw(-1, 1, n, 9, MOST_DOTS).gather(1, part) * draw(0.2, 0.8, n, 1, 1)

    delay, push = whole(0, longest_delay, n, 1), draw(0.1, 0.7, n, 1)
    when = torch.arange(FRAMES, device=device)[None]
    player, copycat = draw(0, 1, n) > 0.15, draw(0, 1, n) < 0.2
    for dot, late, here in ((0, 0, player), (1, 2, player & copycat)):
        source = when - delay - late
        obey = torch.where(source >= 0, pressed.gather(1, source.clamp(min=0)), 0.0) * push
        steer[:, :, dot] = torch.where(here[:, None], obey, steer[:, :, dot])

    edge = torch.tensor([30.0, 15.0], device=device)
    place = edge + (torch.tensor([WIDTH, HEIGHT], device=device) - 2 * edge) * draw(0, 1, n, MOST_DOTS, 2)
    path = simulate(place, draw(-0.6, 0.6, n, MOST_DOTS, 2), steer, draw(0.7, 0.95, n, 1))
    follows = (draw(0, 1, n) < 0.3) & player
    path = torch.where(follows[:, None, None, None], path - path[:, :, :1], path)
    return path, exists, keys, torch.where(player, 0, MOST_DOTS)


def imperfect_tracking(path, generator):
    """Real tracks are not perfect: a little noise, and sometimes two tracks swap their past."""
    n, frames, dots, _ = path.shape
    path = path + 0.15 * torch.randn(path.shape, device=path.device, generator=generator)
    order = torch.rand(n, dots, device=path.device, generator=generator).argsort(1)[:, None, :, None].expand(-1, frames, -1, 2)
    until = torch.randint(0, 4 * frames, (n, 1, dots, 1), device=path.device, generator=generator)
    early = torch.arange(frames, device=path.device)[None, :, None, None] < torch.where(until < frames, until, 0)
    return torch.where(early, path.gather(2, order), path)


def features(path, exists, keys):
    """Per dot: sideways and vertical speed without the camera (the median over all dots), and our keys."""
    speed = path.diff(dim=1)
    ordered = torch.where(exists[:, None, :, None], speed, torch.inf).sort(2).values
    count = exists.sum(1)[:, None, None, None].expand(-1, speed.shape[1], 1, 2)
    camera = (ordered.gather(2, (count - 1) // 2) + ordered.gather(2, count // 2)) / 2
    speed = torch.where(exists[:, None, :, None], speed - camera, 0.0).permute(0, 2, 1, 3).flatten(2) / 3
    pressed = keys.repeat_interleave(FRAMES_PER_KEY, 1)[:, None].expand(-1, speed.shape[1], -1)
    return torch.cat([speed, pressed], -1)


class Pointer(nn.Module):
    """Every dot becomes one token. The dots look at each other. Then each dot, and "nobody", gets a score."""

    def __init__(self, width=256, layers=4):
        super().__init__()
        self.read = nn.Sequential(nn.Linear(3 * FRAMES, width), nn.GELU(), nn.Linear(width, width), nn.GELU(), nn.Linear(width, width))
        self.nobody = nn.Parameter(torch.zeros(1, 1, width))
        block = nn.TransformerEncoderLayer(width, 8, 4 * width, dropout=0.0, activation="gelu", batch_first=True, norm_first=True)
        self.compare = nn.TransformerEncoder(block, layers, enable_nested_tensor=False)
        self.score = nn.Sequential(nn.LayerNorm(width), nn.Linear(width, 1))

    def forward(self, x, exists):
        tokens = torch.cat([self.read(x), self.nobody.expand(len(x), -1, -1)], 1)
        exists = torch.cat([exists, exists.new_ones(len(x), 1)], 1)
        scores = self.score(self.compare(tokens, src_key_padding_mask=~exists))[..., 0].float()
        return scores.masked_fill(~exists, -torch.inf)         # the last column means "nobody"
