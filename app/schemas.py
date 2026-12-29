from pydantic import BaseModel


class TopKItem(BaseModel):
    label: str
    label_cn: str
    probability: float


class PredictResponse(BaseModel):
    image: str
    label: str
    label_cn: str
    confidence: float
    topk: list[TopKItem]
    classes: list[str]
    probabilities: list[float]