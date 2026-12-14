# Findings (2026-12-14)

- Cloud API key: 1Password "NexoGRX Automation" → item `75poichgripcfermrbvh5fweuu` (title has a trailing space), field `credential`.
- Cloud API: curtain H70B1 has NO segment control (whole colour, scenes, DIY scenes only).
  H70C5 string lights, 4× H6072 lamps and H60B0 uplighter DO have segmentedColorRgb.
- LAN: curtain answers at 192.168.6.221 (fw wifi 2.00.30). turn / brightness / colorwc / devStatus all work.
- Razer streaming WORKS (confirmed by eye 2026-12-14): 20 segments map to 20 columns left→right; header flag 0 and 1 both render. ~15 fps sent fine. Untested: more than 20 segments (packet length byte caps one frame at 84 segments), vertical control.
