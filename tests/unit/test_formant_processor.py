"""Unit tests for FormantProcessor (QA_TEST_PLAN section 11.4, TC-FORM-001 to TC-FORM-003).

TDD status: GREEN. FormantProcessor is implemented in src/svs/dsp/formants.py and all
tests pass. (Interface approved 2026-12-09; see TDD section 18.4.)

Scope: TC-FORM-001 (each vowel uses its configured formants; finite, valid output),
TC-FORM-002 (vowels are spectrally distinguishable), TC-FORM-003 (invalid formant
configuration). Requirements: SRS-SYN-003, PRD FR-010, TDD section 18, TSD section 22,
QMP section 29 (correct parameter application, stable processing, vowel
differentiation, voice-specific configuration, independence from fundamental pitch),
CD section 4 (formant baseline).

Interface and decisions approved by the Product Owner on 2026-12-09 (TDD section 18.4):

    svs.dsp.formants.FormantProcessor()
        process(samples, vowel, voice_profile, sample_rate) -> AudioBuffer

    samples        1-D array-like of finite numbers (a mono source signal)
    vowel          one of "a", "e", "i", "o" (case-sensitive)
    voice_profile  VoiceProfile; its formants[vowel] is (F1, F2, F3) in Hz
    sample_rate    int from 1 to 192000

  - Module svs.dsp.formants. The input is an array of samples, not an AudioBuffer; the
    result is a mono AudioBuffer with exactly as many frames as the input (no ring-out
    appended). Processing is stateless with zero initial conditions, linear,
    deterministic (SRS-SYN-005), and does not modify its input; silence in gives
    silence out.
  - Formant frequencies come only from voice_profile.formants[vowel]; the CD baseline
    lives in the voice profiles. The shipped profiles all carry the CD baseline, so
    voice-specific behavior is tested with profiles built by dataclasses.replace.
  - Filter: a cascade of three second-order resonators at F1, F2 and F3 with fixed
    bandwidths of 80, 100 and 120 Hz (module constants), scaled to unity peak gain over
    the resonators used. The tests pin peak locations and unity peak gain, not the
    bandwidths; the response above 8 kHz is below 10 percent of the peak.
  - Nyquist: a formant at or above sample_rate / 2 is omitted and the rest apply; if
    F1 is at or above Nyquist, AudioError is raised.
  - Validation covers only the selected vowel (whole-profile validation is the
    registry's job). Errors: vowel other than a, e, i, o -> ValidationError; a
    voice_profile that is not a VoiceProfile -> SynthesisError; no entry for the
    vowel, or an entry that is not three finite numbers above zero (no bool) ->
    ConfigurationError; samples that are not a non-empty 1-D array-like of finite
    numbers, or an invalid sample_rate -> AudioError.
  - TC-FORM-002's listening evaluation is a separate manual acceptance activity; the
    spectral tests here are automated evidence only.

Frequency responses are measured by passing a unit impulse through the processor (the
FFT of the output is the response). Peak locations must fall within 8 percent of each
configured formant and be local maxima of the response (QA section 7.3; a test-analysis
tolerance, not a filter-accuracy requirement).
"""

import dataclasses
import math
from pathlib import Path

import numpy as np
import pytest

from svs.audio.buffer import AudioBuffer
from svs.domain.errors import AudioError, ConfigurationError, SynthesisError, ValidationError
from svs.dsp.formants import FormantProcessor
from svs.synthesis.harmonics import HarmonicGenerator
from svs.voices.registry import VoiceRegistry

RATE = 44100
VOWELS = ["a", "e", "i", "o"]
SHIPPED_VOICES = Path(__file__).resolve().parents[2] / "config" / "voices"
ALTO = VoiceRegistry(SHIPPED_VOICES).get("alto")

# CD section 4 (Profile A, normative).
CD_FORMANTS = {
    "a": (800.0, 1150.0, 2900.0),
    "e": (500.0, 1700.0, 2500.0),
    "i": (300.0, 2200.0, 3000.0),
    "o": (500.0, 900.0, 2400.0),
}
PEAK_TOLERANCE = 0.08  # fraction of the formant frequency


def with_formants(**overrides):
    """ALTO with some vowels' formants replaced."""
    formants = {**dict(ALTO.formants), **overrides}
    return dataclasses.replace(ALTO, formants=formants)


def impulse(frames=2 * RATE):
    samples = np.zeros(frames)
    samples[0] = 1.0
    return samples


def response(vowel, profile=ALTO, rate=RATE):
    """(frequencies, magnitude) of the processor for `vowel`, from an impulse."""
    output = FormantProcessor().process(impulse(2 * rate), vowel, profile, rate)
    return np.fft.rfftfreq(len(output), 1.0 / rate), np.abs(np.fft.rfft(output.samples))


def peak_near(frequencies, magnitude, target):
    """Frequency of the response maximum within PEAK_TOLERANCE of `target`.

    Fails unless it is a genuine local maximum (not on the edge of the window).
    """
    low, high = target * (1 - PEAK_TOLERANCE), target * (1 + PEAK_TOLERANCE)
    window = np.flatnonzero((frequencies >= low) & (frequencies <= high))
    best = int(window[np.argmax(magnitude[window])])
    assert window[0] < best < window[-1], f"no peak near {target} Hz"
    assert magnitude[best] >= magnitude[best - 1]
    assert magnitude[best] >= magnitude[best + 1]
    return float(frequencies[best])


def log_distance(first, second, low=100.0, high=4000.0):
    """RMS difference in dB between two responses over low..high Hz."""
    frequencies, magnitude_a = first
    _, magnitude_b = second
    band = (frequencies >= low) & (frequencies <= high)
    difference = 20.0 * np.log10((magnitude_a[band] + 1e-12) / (magnitude_b[band] + 1e-12))
    return float(np.sqrt(np.mean(difference**2)))


# --- output shape (TC-FORM-001: finite and valid) ----------------------------------------


@pytest.mark.parametrize("vowel", VOWELS)
def test_form_001_returns_mono_audio_buffer_of_the_same_length(vowel):
    source = HarmonicGenerator().generate(220.0, 0.5, RATE, [1.0, 0.7, 0.5, 0.3]).samples

    result = FormantProcessor().process(source, vowel, ALTO, RATE)

    assert isinstance(result, AudioBuffer)
    assert result.channels == 1
    assert result.sample_rate == RATE
    assert result.frame_count == len(source)


@pytest.mark.parametrize("vowel", VOWELS)
def test_form_001_output_is_finite_and_non_silent(vowel):
    source = HarmonicGenerator().generate(220.0, 0.5, RATE, [1.0, 0.7, 0.5, 0.3]).samples

    result = FormantProcessor().process(source, vowel, ALTO, RATE)

    assert np.all(np.isfinite(result.samples))
    assert result.peak > 0.0


@pytest.mark.parametrize("rate", [16000, 22050, 44100, 48000, 96000])
def test_form_001_works_at_common_sample_rates(rate):
    result = FormantProcessor().process(impulse(rate // 2), "a", ALTO, rate)

    assert result.sample_rate == rate
    assert np.all(np.isfinite(result.samples))


def test_form_001_accepts_lists_and_integer_arrays():
    processor = FormantProcessor()

    from_list = processor.process([1.0, 0.0, 0.0, 0.0, 0.0, 0.0], "a", ALTO, RATE)
    from_array = processor.process(np.array([1, 0, 0, 0, 0, 0]), "a", ALTO, RATE)

    assert np.array_equal(from_list.samples, from_array.samples)


# --- TC-FORM-001: each vowel uses its configured formants --------------------------------


@pytest.mark.parametrize("vowel", VOWELS)
def test_form_001_response_peaks_at_each_configured_formant(vowel):
    frequencies, magnitude = response(vowel)

    for formant in CD_FORMANTS[vowel]:
        peak_near(frequencies, magnitude, formant)


@pytest.mark.parametrize("vowel", VOWELS)
def test_form_001_peak_gain_is_unity(vowel):
    _, magnitude = response(vowel)

    assert magnitude.max() == pytest.approx(1.0, abs=1e-3)


@pytest.mark.parametrize("vowel", VOWELS)
def test_form_001_response_falls_away_from_the_formants(vowel):
    frequencies, magnitude = response(vowel)

    far_above = magnitude[(frequencies > 8000) & (frequencies < 12000)]

    assert far_above.max() < 0.1 * magnitude.max()


# --- voice-specific configuration (QMP section 29) ---------------------------------------


def test_form_001_formants_come_from_the_voice_profile():
    profile = with_formants(a=(400.0, 1000.0, 2000.0))

    frequencies, magnitude = response("a", profile)

    for formant in (400.0, 1000.0, 2000.0):
        peak_near(frequencies, magnitude, formant)


def test_form_001_changing_one_vowel_leaves_the_others_unchanged():
    profile = with_formants(a=(400.0, 1000.0, 2000.0))

    for vowel in ("e", "i", "o"):
        assert np.array_equal(response(vowel, profile)[1], response(vowel)[1])


def test_form_001_scaled_formants_move_the_peaks():
    scaled = {v: tuple(f * 1.2 for f in freqs) for v, freqs in CD_FORMANTS.items()}
    profile = dataclasses.replace(ALTO, formants=scaled)

    frequencies, magnitude = response("e", profile)

    for formant in scaled["e"]:
        peak_near(frequencies, magnitude, formant)


# --- TC-FORM-002: vowel differentiation --------------------------------------------------


@pytest.mark.parametrize("first,second", [("a", "e"), ("a", "i"), ("a", "o"), ("e", "i"),
                                          ("e", "o"), ("i", "o")])  # fmt: skip
def test_form_002_vowels_have_distinguishable_spectra(first, second):
    assert log_distance(response(first), response(second)) > 3.0


@pytest.mark.parametrize("vowel", VOWELS)
def test_form_002_a_vowel_matches_itself(vowel):
    assert log_distance(response(vowel), response(vowel)) == 0.0


def test_form_002_first_formant_orders_the_vowels():
    first_formant = {}
    for vowel in VOWELS:
        frequencies, magnitude = response(vowel)
        first_formant[vowel] = peak_near(frequencies, magnitude, CD_FORMANTS[vowel][0])

    assert first_formant["i"] < first_formant["e"] < first_formant["a"]
    assert first_formant["i"] < first_formant["o"] < first_formant["a"]


def test_form_002_second_formant_orders_the_vowels():
    second_formant = {}
    for vowel in VOWELS:
        frequencies, magnitude = response(vowel)
        second_formant[vowel] = peak_near(frequencies, magnitude, CD_FORMANTS[vowel][1])

    assert second_formant["o"] < second_formant["a"] < second_formant["e"] < second_formant["i"]


@pytest.mark.parametrize("vowel", VOWELS)
def test_form_002_different_vowels_give_different_output_for_the_same_source(vowel):
    source = HarmonicGenerator().generate(220.0, 0.3, RATE, [1.0] * 20).samples
    processor = FormantProcessor()
    this = processor.process(source, vowel, ALTO, RATE).samples

    for other in VOWELS:
        if other != vowel:
            assert not np.allclose(this, processor.process(source, other, ALTO, RATE).samples)


# --- independence from the fundamental pitch (QMP section 29) ----------------------------


@pytest.mark.parametrize("f0", [110, 220, 440])
@pytest.mark.parametrize("vowel", ["a", "i"])
def test_form_001_harmonics_follow_the_same_response_at_any_pitch(f0, vowel):
    harmonics = (8000 // f0) - 1
    source = HarmonicGenerator().generate(float(f0), 1.0, RATE, [1.0] * harmonics)
    # Equal-weight harmonics are normalized by their count: each has amplitude 1 / harmonics.
    processed = FormantProcessor().process(source.samples, vowel, ALTO, RATE)
    steady = processed.samples[RATE // 2 :]  # second half: whole cycles, transient gone
    spectrum = np.abs(np.fft.rfft(steady)) * 2.0 / len(steady)
    frequencies, magnitude = response(vowel)

    for k in range(1, harmonics + 1):
        measured = spectrum[int(k * f0 * len(steady) / RATE)] * harmonics
        expected = np.interp(k * f0, frequencies, magnitude)
        assert measured == pytest.approx(expected, abs=2e-3)


# --- linearity, determinism, statelessness -----------------------------------------------


def test_form_001_output_scales_with_the_input():
    source = HarmonicGenerator().generate(220.0, 0.2, RATE, [1.0, 0.5, 0.25]).samples
    processor = FormantProcessor()

    full = processor.process(source, "o", ALTO, RATE).samples
    half = processor.process(source * 0.5, "o", ALTO, RATE).samples

    assert np.allclose(half, full * 0.5, rtol=0.0, atol=1e-12)


@pytest.mark.parametrize("vowel", VOWELS)
def test_form_001_silence_in_gives_silence_out(vowel):
    result = FormantProcessor().process(np.zeros(1000), vowel, ALTO, RATE)

    assert result.peak == 0.0
    assert len(result) == 1000


def test_form_001_identical_calls_are_bit_identical():
    source = HarmonicGenerator().generate(261.63, 0.3, RATE, [1.0, 0.7, 0.4]).samples
    processor = FormantProcessor()

    first = processor.process(source, "e", ALTO, RATE)
    second = processor.process(source, "e", ALTO, RATE)

    assert np.array_equal(first.samples, second.samples)


def test_form_001_processor_keeps_no_state_between_calls():
    source = HarmonicGenerator().generate(261.63, 0.2, RATE, [1.0, 0.7, 0.4]).samples
    used = FormantProcessor()
    used.process(impulse(500), "i", ALTO, RATE)
    used.process(np.ones(300), "a", ALTO, 8000)

    fresh = FormantProcessor()

    assert np.array_equal(
        used.process(source, "o", ALTO, RATE).samples,
        fresh.process(source, "o", ALTO, RATE).samples,
    )


def test_form_001_input_is_not_modified():
    source = HarmonicGenerator().generate(220.0, 0.1, RATE, [1.0, 0.5]).samples
    before = source.copy()

    FormantProcessor().process(source, "a", ALTO, RATE)

    assert np.array_equal(source, before)


def test_form_001_long_noisy_input_stays_stable():
    noise = np.random.default_rng(12345).standard_normal(10 * RATE)

    result = FormantProcessor().process(noise, "a", ALTO, RATE)

    assert np.all(np.isfinite(result.samples))
    assert result.peak < 100.0


# --- Nyquist handling (high-frequency safety) --------------------------------------------


def test_form_001_formants_at_or_above_nyquist_are_omitted():
    # Nyquist is 3000 Hz at a 6000 Hz rate, so the 3000 Hz F3 of "i" is omitted.
    frequencies, magnitude = response("i", rate=6000)

    peak_near(frequencies, magnitude, 300.0)
    peak_near(frequencies, magnitude, 2200.0)
    assert np.all(np.isfinite(magnitude))


def test_form_001_first_formant_at_or_above_nyquist_rejected():
    # Nyquist is 750 Hz at a 1500 Hz rate, below the 800 Hz F1 of "a".
    with pytest.raises(AudioError):
        FormantProcessor().process(impulse(100), "a", ALTO, 1500)


# --- TC-FORM-003: invalid configuration --------------------------------------------------


@pytest.mark.parametrize("bad", ["u", "A", "", "ae", "do", None, 1, ["a"]])
def test_form_003_unknown_vowel_rejected(bad):
    with pytest.raises(ValidationError):
        FormantProcessor().process(impulse(100), bad, ALTO, RATE)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", ["alto", None, {"a": (1, 2, 3)}, 1])
def test_form_003_voice_profile_must_be_a_voice_profile(bad):
    with pytest.raises(SynthesisError):
        FormantProcessor().process(impulse(100), "a", bad, RATE)  # type: ignore[arg-type]


def test_form_003_profile_without_the_vowel_rejected():
    formants = {k: v for k, v in dict(ALTO.formants).items() if k != "e"}
    profile = dataclasses.replace(ALTO, formants=formants)

    with pytest.raises(ConfigurationError):
        FormantProcessor().process(impulse(100), "e", profile, RATE)


@pytest.mark.parametrize(
    "bad",
    [
        (800.0, 1150.0),
        (800.0, 1150.0, 2900.0, 3500.0),
        (),
        (0.0, 1150.0, 2900.0),
        (800.0, -1150.0, 2900.0),
        (800.0, 1150.0, math.nan),
        (800.0, math.inf, 2900.0),
        ("800", 1150.0, 2900.0),
        (None, 1150.0, 2900.0),
        (True, 1150.0, 2900.0),
        (800.0, 1150.0, 10**400),
        "abc",
        None,
        800.0,
    ],
)
def test_form_003_invalid_formant_entry_rejected(bad):
    profile = with_formants(a=bad)

    with pytest.raises(ConfigurationError):
        FormantProcessor().process(impulse(100), "a", profile, RATE)


def test_form_003_invalid_entry_for_another_vowel_does_not_matter():
    profile = with_formants(e=(0.0, 0.0, 0.0))

    result = FormantProcessor().process(impulse(100), "a", profile, RATE)

    assert np.all(np.isfinite(result.samples))


@pytest.mark.parametrize("bad", [0, -44100, 44100.0, 44100.5, "44100", None, True, math.nan])
def test_form_003_invalid_sample_rate_rejected(bad):
    with pytest.raises(AudioError):
        FormantProcessor().process(impulse(100), "a", ALTO, bad)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "bad",
    [
        [],
        np.array([]),
        [math.nan, 0.0],
        [0.0, math.inf],
        ["a", "b"],
        [None],
        [[0.0, 1.0], [1.0, 0.0]],
        np.zeros((4, 2)),
        "abc",
        None,
        1.0,
    ],
)
def test_form_003_invalid_samples_rejected(bad):
    with pytest.raises(AudioError):
        FormantProcessor().process(bad, "a", ALTO, RATE)  # type: ignore[arg-type]


def test_form_003_invalid_input_does_not_corrupt_later_calls():
    processor = FormantProcessor()
    baseline = processor.process(impulse(2000), "a", ALTO, RATE).samples

    with pytest.raises(ValidationError):
        processor.process(impulse(2000), "u", ALTO, RATE)

    assert np.array_equal(processor.process(impulse(2000), "a", ALTO, RATE).samples, baseline)


# --- maximum sample rate (approved 2026-12-09) -------------------------------------------


def test_form_001_maximum_sample_rate_accepted():
    result = FormantProcessor().process(impulse(100), "a", ALTO, 192000)

    assert result.sample_rate == 192000
    assert np.all(np.isfinite(result.samples))


@pytest.mark.parametrize("rate", [192001, 384000, 10**9, 10**30])
def test_form_003_sample_rate_above_maximum_rejected(rate):
    with pytest.raises(AudioError):
        FormantProcessor().process(impulse(100), "a", ALTO, rate)


# --- maximum frame count (approved 2026-12-09) -------------------------------------------


def test_form_003_input_above_the_maximum_frame_count_rejected_before_copying():
    # A broadcast view holds no memory, so this checks the size is tested before any copy.
    too_long = np.broadcast_to(np.float64(0.0), (2**25 + 1,))

    with pytest.raises(AudioError):
        FormantProcessor().process(too_long, "a", ALTO, RATE)


def test_form_001_frame_count_limit_is_inclusive(monkeypatch):
    monkeypatch.setattr("svs.dsp.formants.MAX_FRAMES", 100)
    processor = FormantProcessor()

    assert processor.process(impulse(100), "a", ALTO, RATE).frame_count == 100
    with pytest.raises(AudioError):
        processor.process(impulse(101), "a", ALTO, RATE)
