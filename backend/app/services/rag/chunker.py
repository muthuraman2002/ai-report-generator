from dataclasses import dataclass


@dataclass(frozen=True)
class TextChunk:
    text: str
    index: int


class DocumentChunker:
    def __init__(self, chunk_size: int = 1200, overlap: int = 150) -> None:
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk(self, text: str) -> list[TextChunk]:
        normalized = " ".join(text.split())
        chunks: list[TextChunk] = []
        start = 0
        while start < len(normalized):
            end = min(start + self.chunk_size, len(normalized))
            chunks.append(TextChunk(text=normalized[start:end], index=len(chunks)))
            if end == len(normalized):
                break
            start = max(0, end - self.overlap)
        return chunks
