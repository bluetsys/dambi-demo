"""Bareun on loopback only. Authentication failures must not echo the key."""
import os


def client():
    from bareunpy import Tagger
    key = os.environ.get("BAREUN_API_KEY")
    if not key:
        raise RuntimeError("Missing BAREUN_API_KEY")
    return Tagger(key, "127.0.0.1", 5656)


def tag(engine, text, split=False):
    try:
        result = engine.tag(text, auto_split=split)
    except Exception as exc:
        raise RuntimeError("Local Bareun request failed. Check server and key. "
                           + type(exc).__name__) from None
    if result.is_truncated():
        raise ValueError("Bareun returned a truncated response")
    return result


def pos(engine, text):
    return tag(engine, text).pos()


def batch_pos(engine, texts):
    """Use explicit sentence boundaries only for accuracy, never for latency."""
    from bareunpy import Tagged
    from bareunpy.bareun.language_service_pb2 import AnalyzeSyntaxResponse
    output = []
    for start in range(0, len(texts), 24):
        batch = texts[start:start+24]
        try:
            result = engine.taglist(batch)
        except Exception as exc:
            raise RuntimeError("Local Bareun batch failed. Check server and key. "
                               + type(exc).__name__) from None
        sentences = result.sentences()
        if result.is_truncated() or len(sentences)!=len(batch):
            output.extend(pos(engine,t) for t in batch)
            continue
        for text,sent in zip(batch,sentences):
            output.append(Tagged(text, AnalyzeSyntaxResponse(sentences=[sent])).pos())
    return output
