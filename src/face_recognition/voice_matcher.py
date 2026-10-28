
import os
import tempfile

import librosa
import numpy as np
from resemblyzer import VoiceEncoder, preprocess_wav


# Load the model once and reuse it instead of loading it for every recording.
_ENCODER = None


def get_voice_encoder():
    """Return the shared CPU voice encoder."""
    global _ENCODER

    if _ENCODER is None:
        _ENCODER = VoiceEncoder(device="cpu")

    return _ENCODER


def generate_voice_embedding(audio_bytes, filename):
    """
    Convert recorded audio into a validated 256-dimensional voice embedding.

    Parameters:
        audio_bytes: Audio file content as bytes.
        filename: Filename used to identify the audio format.

    Returns:
        A list containing 256 floating-point values.
    """
    suffix = os.path.splitext(filename)[1].lower()

    supported_formats = {".wav", ".mp3", ".m4a", ".ogg", ".flac"}

    if suffix not in supported_formats:
        raise ValueError(
            "Please provide WAV, MP3, M4A, OGG, or FLAC audio."
        )

    if not audio_bytes:
        raise ValueError("The audio recording is empty.")

    temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=suffix,
            delete=False,
        ) as audio_file:
            audio_file.write(audio_bytes)
            temporary_path = audio_file.name

        # Decode audio, convert to mono, and resample to 16 kHz.
        wav, _ = librosa.load(
            temporary_path,
            sr=16000,
            mono=True,
        )

        if len(wav) < 16000:
            raise ValueError(
                "Please record at least one second of speech."
            )

        if not np.isfinite(wav).all():
            raise ValueError("The audio contains invalid values.")

        if np.max(np.abs(wav)) < 0.01:
            raise ValueError(
                "No usable audio signal detected. Please record again."
            )

        # Prepare the waveform for Resemblyzer.
        processed_wav = preprocess_wav(
            wav,
            source_sr=16000,
        )

        if len(processed_wav) < 16000:
            raise ValueError(
                "Not enough usable speech was detected. "
                "Please record a longer, clearer sample."
            )

        # Generate the voice embedding.
        encoder = get_voice_encoder()
        embedding = encoder.embed_utterance(processed_wav)

        embedding = np.asarray(
            embedding,
            dtype=np.float32,
        )

        if embedding.shape != (256,):
            raise ValueError(
                "The generated voice embedding has an invalid shape."
            )

        if not np.isfinite(embedding).all():
            raise ValueError(
                "The generated voice embedding contains invalid values."
            )

        if np.linalg.norm(embedding) == 0:
            raise ValueError(
                "The generated voice embedding is invalid."
            )

        return embedding.tolist()

    finally:
        if temporary_path and os.path.exists(temporary_path):
            os.remove(temporary_path)


def compare_voice_embeddings(
    registered_embedding,
    new_embedding,
):
    """
    Calculate cosine similarity between two voice embeddings.

    Returns:
        A float between -1 and 1. Higher values indicate greater
        similarity between the two embedding vectors.

    This function reports similarity only. It does not establish
    identity or automatically approve attendance.
    """

    def validate_embedding(embedding, label):
        if not isinstance(embedding, (list, tuple, np.ndarray)):
            raise ValueError(
                f"{label} must be a list or array of 256 numbers."
            )

        vector = np.asarray(embedding, dtype=np.float64)

        if vector.shape != (256,):
            raise ValueError(
                f"{label} must contain exactly 256 values."
            )

        if not np.isfinite(vector).all():
            raise ValueError(
                f"{label} contains invalid numerical values."
            )

        norm = np.linalg.norm(vector)

        if norm == 0:
            raise ValueError(
                f"{label} cannot be a zero vector."
            )

        return vector, norm

    registered, registered_norm = validate_embedding(
        registered_embedding,
        "Registered embedding",
    )

    new, new_norm = validate_embedding(
        new_embedding,
        "New embedding",
    )

    similarity = np.dot(
        registered,
        new,
    ) / (registered_norm * new_norm)

    # Protect against tiny floating-point rounding errors.
    similarity = float(np.clip(similarity, -1.0, 1.0))

    return similarity
