"""Swagger UI с локальными файлами, доступный без внешнего CDN."""
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.openapi.docs import get_swagger_ui_html, get_swagger_ui_oauth2_redirect_html
from fastapi.staticfiles import StaticFiles


def enable_local_docs(app: FastAPI) -> None:
    app.mount(
        "/docs-assets",
        StaticFiles(directory=Path(__file__).parent / "static" / "swagger-ui"),
        name="docs-assets",
    )

    @app.get("/docs", include_in_schema=False)
    def docs(request: Request):
        prefix = request.scope.get("root_path", "").rstrip("/")
        return get_swagger_ui_html(
            openapi_url=f"{prefix}{app.openapi_url}",
            title=f"{app.title} - Swagger UI",
            swagger_js_url=f"{prefix}/docs-assets/swagger-ui-bundle.js",
            swagger_css_url=f"{prefix}/docs-assets/swagger-ui.css",
            swagger_favicon_url=f"{prefix}/docs-assets/favicon-32x32.png",
            oauth2_redirect_url=f"{prefix}/docs/oauth2-redirect",
            swagger_ui_parameters={"validatorUrl": None},
        )

    @app.get("/docs/oauth2-redirect", include_in_schema=False)
    def oauth2_redirect():
        return get_swagger_ui_oauth2_redirect_html()
