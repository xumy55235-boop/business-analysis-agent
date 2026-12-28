"""Multimodal Vision Financial OCR & Voice BI Executive Briefing module (v3.2.0)."""

from ba_agent.multimodal.vision_voice import (
    VisionExtractionResult,
    VoiceBriefingArtifact,
    VoiceQueryTranscriptResult,
    build_executive_briefing_script,
    extract_table_from_filing_image,
    generate_synthetic_filing_chart_image,
    generate_synthetic_voice_query_wav,
    normalize_bi_voice_transcript,
    synthesize_executive_voice_briefing,
    transcribe_voice_bi_query,
)

__all__ = [
    "VisionExtractionResult",
    "VoiceBriefingArtifact",
    "VoiceQueryTranscriptResult",
    "build_executive_briefing_script",
    "extract_table_from_filing_image",
    "generate_synthetic_filing_chart_image",
    "generate_synthetic_voice_query_wav",
    "normalize_bi_voice_transcript",
    "synthesize_executive_voice_briefing",
    "transcribe_voice_bi_query",
]
