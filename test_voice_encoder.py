
import numpy as np
from resemblyzer import VoiceEncoder

# Create the voice encoder on the CPU.
encoder = VoiceEncoder(device="cpu")

# Generate a test audio signal (1 second of silence).
sample_rate = 16000
audio = np.zeros(sample_rate, dtype=np.float32)

# Generate a voice embedding from the audio.
embedding = encoder.embed_utterance(audio)

print("Embedding shape:", embedding.shape)
print("Embedding data type:", embedding.dtype)
print("Embedding contains only finite values:", np.isfinite(embedding).all())
