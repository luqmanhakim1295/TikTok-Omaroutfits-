Kurta Ammar beat-sync test (owner 2026-12-30: "edit video kurta ammar tu ikut rhythm music ni, no vo";
"pastikan video ada soul dengan movement, zoom"). Music: owner's uploaded TikTok sound, used from 48.344 s
(the drop, 90 bpm), --delay 0.04. Cuts on the strong hits; tools/beat_fx.py: punch 10 % on every cut,
pulses 0.04:0.05 4.045:0.04 6.716:0.02 10.733:0.02, zoom blur at 2.7 and 10.0667, fade 0.35 s, trim 14.70.
render_plan.py plan.json -> beat_fx -> feature_text (editorial) -> raya_fx --theme raya -> watermark --spots -> music_mix.
Measured cut-to-hit offsets: within +-42 ms.
