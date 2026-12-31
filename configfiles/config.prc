###########################################################
###                                                     ###
###             Toontown Configuration File             ###
###                                                     ###
###########################################################

# Controls several aspects of the default rendering window.
window-title Toontown
icon-filename phase_3/models/gui/toontown.ico
cursor-filename phase_3/models/gui/toonmono.cur

# Specifies various server attributes.
server-data-folder data/
server-version sv2027.1
server-failover 80 443
tt-specific-login true
# If true, individual TCP packets are not sent immediately,
# but rather they are collected together and accumulated to be sent periodically as one larger TCP packet.
# This cuts down on overhead from the TCP/IP protocol, especially if many small packets need to be sent
# on the same connection, but it introduces additional latency (since packets must be held before they can be sent).
collect-tcp true
want-magic-words true

# Toggles various developer options; for debugging purposes.
want-dev false

# Where to load our dclass definitions.
dc-file configfiles/toontown.dc

# Enable audio using our chosen audio library:
audio-library-name p3openal_audio
audio-sfx-active true
audio-music-active true

# Choose which graphics GSG to use for rendering,
# and supply fallbacks in-case load-display fails.
load-display pandagl
aux-display pandagl
aux-display pandadx9
aux-display tinydisplay
depth-bits 24

# Specifies where to load visual assets from, and
# what type of model to use.
model-path assets
default-model-extension .bam
vfs-case-sensitive false

# Controls the amount of output Panda gives for various categories.
# The security levels, in order, are "spam", "debug", "info", "warning", and "error".
notify-level-collide warning
notify-level-chan warning
notify-level-gobj warning
notify-level-loader warning
notify-timestamp true
notify-integrate false
default-directnotify-level info
console-output true

# If this is true, more accurate but more expensive fog computations are performed.
dx-use-rangebased-fog true

# Set this true to have all CollisionTraversers in the world respect the previous frame's transform (position) for a given object when determining motion for collision tests.
respect-prev-transform true

# Handles text visuals.
direct-wtext false
on-screen-debug-font ImpressBT.ttf
text-minfilter linear_mipmap_linear
text-use-harfbuzz false

# Login methods include: "auto", "green", "blue", "playToken", "DISLToken", and "gameServer"
required-login playToken

# Merges different LODs into a single common bundle (joint hierarchy)
merge-lod-bundles false
# This will cause events to trigger at the same time we interact with walls
early-event-sphere true

# This will disable the client-sided news page
want-news-page false
