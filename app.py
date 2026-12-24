"""Учебный API кредитного скоринга. Только синтетические данные."""
from contextlib import asynccontextmanager
from pathlib import Path
import pickle
from typing import Annotated, Literal

import numpy as np
from fastapi import Depends, FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, ConfigDict, Field

from train_dummy import MODEL_PATH
from docs_ui import enable_local_docs

templates = Jinja2Templates(directory=Path(__file__).with_name("templates"))

Age = Annotated[int, Field(ge=0, le=120)]
Income = Annotated[int, Field(ge=0, le=100_000_000)]
History = Annotated[int, Field(ge=0, le=1)]


class CreditApplication(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    age: Age
    income: Income
    history: History

    def row(self) -> list[int]:
        return [self.age, self.income, self.history]


class Prediction(BaseModel):
    approved: bool
    probability: float = Field(ge=0, le=1)


class ModelInfo(BaseModel):
    name: str
    version: str
    training_examples: int


class Scorer:
    def __init__(self):
        # Загружайте только артефакт, созданный собственным train_dummy.py.
        with MODEL_PATH.open("rb") as file:
            self.model = pickle.load(file)

    def predict(self, applications: list[CreditApplication]) -> list[Prediction]:
        features = np.array([application.row() for application in applications])
        labels = self.model.predict(features)
        probabilities = self.model.predict_proba(features)
        positive_index = list(self.model.classes_).index(1)
        return [
            Prediction(approved=bool(label), probability=round(float(proba[positive_index]), 2))
            for label, proba in zip(labels, probabilities)
        ]


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.model = Scorer()
    try:
        yield
    finally:
        del app.state.model


def create_base_app() -> FastAPI:
    application = FastAPI(
        title="Credit Scoring API",
        description="Учебный пример на восьми синтетических наблюдениях.",
        version="1.0",
        lifespan=lifespan,
        docs_url=None,
    )
    enable_local_docs(application)
    return application


app = create_base_app()


def get_model(request: Request) -> Scorer:
    return request.app.state.model


Model = Annotated[Scorer, Depends(get_model)]


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(request=request, name="form.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/model")
def metadata(model: Model) -> ModelInfo:
    return ModelInfo(name="Logistic Regression", version="credit-demo-1", training_examples=8)


@app.post("/predict")
def predict(application: CreditApplication, model: Model) -> Prediction:
    return model.predict([application])[0]


@app.post("/predict/batch")
def batch(
    applications: Annotated[list[CreditApplication], Field(min_length=1, max_length=32)],
    model: Model,
) -> list[Prediction]:
    return model.predict(applications)


@app.post("/predict/form", response_class=HTMLResponse)
def predict_form(
    request: Request,
    model: Model,
    age: Annotated[Age, Form()],
    income: Annotated[Income, Form()],
    history: Annotated[History, Form()],
):
    application = CreditApplication(age=age, income=income, history=history)
    result = model.predict([application])[0]
    return templates.TemplateResponse(
        request=request, name="result.html", context=result.model_dump()
    )
