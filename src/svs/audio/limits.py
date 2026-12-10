"""Audio limits shared by the components that handle sample rates and buffers (CD section 8)."""

MAX_SAMPLE_RATE = 192_000
MAX_FRAMES = 2**25  # 33,554,432 frames per event or buffer
