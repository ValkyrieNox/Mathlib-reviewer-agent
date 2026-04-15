"""FastAPI application exposing the Mathlib reviewer service."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, UploadFile

from mathlib_review_agent.reviewer.runtime import load_reviewer_runtime_bundle

from .runtime import (
    SERVICE_NAME,
    build_inline_review_case,
    load_review_case_from_payload,
    run_review_case,
    run_review_from_paths,
)
from .schemas import (
    CodeReviewRequest,
    HealthResponse,
    PRPathsReviewRequest,
    ReviewOptions,
    ReviewResponse,
)


def _default_repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _resolve_repo_root(repo_root: str | None) -> Path:
    return Path(repo_root).expanduser().resolve() if repo_root else _default_repo_root()


def _response_from_result(*, input_kind: str, request: dict[str, Any], result: dict[str, Any]) -> dict[str, Any]:
    payload = {
        "input_kind": input_kind,
        "request": request,
    }
    payload.update(result)
    return payload


def _review_options_from_model(model: ReviewOptions) -> dict[str, Any]:
    return model.model_dump()


def _execution_kwargs(options: ReviewOptions) -> dict[str, Any]:
    return {
        "max_findings": options.max_findings,
        "enable_leansearch": options.enable_leansearch,
        "deep_review_mode": options.deep_review_mode,
        "deep_review_model": options.review_model,
        "deep_review_base_url": options.review_base_url,
        "deep_review_reasoning_effort": options.review_reasoning_effort,
        "include_evaluation": options.include_evaluation,
        "evaluation_mode": options.evaluation_mode,
        "line_window": options.line_window,
        "judge_model": options.judge_model,
        "judge_base_url": options.judge_base_url,
        "judge_reasoning_effort": options.judge_reasoning_effort,
        "judge_shortlist_k": options.judge_shortlist_k,
    }


def create_app(*, repo_root: Path | None = None) -> FastAPI:
    repo_root = repo_root or _default_repo_root()
    bundle = load_reviewer_runtime_bundle(repo_root)

    app = FastAPI(
        title="Mathlib Reviewer Service",
        version="0.1.0",
        description="Local HTTP service for Mathlib PR and inline code review.",
    )

    @app.get("/healthz", response_model=HealthResponse)
    def healthz() -> dict[str, str]:
        return {
            "service": SERVICE_NAME,
            "reviewer_pack": bundle.reviewer_pack.pack_key,
            "support_pack": bundle.support_pack.pack_key,
            "policy_pack": bundle.policy_pack.pack_key,
        }

    @app.get("/v1/meta")
    def meta() -> dict[str, Any]:
        return {
            "service": SERVICE_NAME,
            "repo_root": str(repo_root),
            "reviewer_pack": bundle.reviewer_pack.pack_key,
            "support_pack": bundle.support_pack.pack_key,
            "policy_pack": bundle.policy_pack.pack_key,
            "slots": [slot.slot_key for slot in bundle.reviewer_pack.slots],
        }

    @app.post("/v1/review/pr-paths", response_model=ReviewResponse)
    def review_pr_paths(request: PRPathsReviewRequest) -> dict[str, Any]:
        effective_repo_root = _resolve_repo_root(request.repo_root)
        try:
            result = run_review_from_paths(
                repo_root=effective_repo_root,
                pr_json_path=Path(request.pr_json_path),
                pr_diff_path=Path(request.pr_diff_path),
                mode=request.mode,
                **_execution_kwargs(request),
            )
        except RuntimeError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return _response_from_result(
            input_kind="pr-paths",
            request=_review_options_from_model(request),
            result=result,
        )

    @app.post("/v1/review/pr-files", response_model=ReviewResponse)
    async def review_pr_files(
        pr_json_file: UploadFile = File(...),
        pr_diff_file: UploadFile = File(...),
        repo_root: str | None = Form(None),
        mode: str = Form("dataset"),
        max_findings: int = Form(12),
        enable_leansearch: bool = Form(True),
        deep_review_mode: str = Form("hybrid"),
        review_model: str | None = Form(None),
        review_base_url: str | None = Form(None),
        review_reasoning_effort: str | None = Form(None),
        include_evaluation: bool = Form(False),
        evaluation_mode: str = Form("heuristic"),
        line_window: int = Form(25),
        judge_model: str | None = Form(None),
        judge_base_url: str | None = Form(None),
        judge_reasoning_effort: str | None = Form(None),
        judge_shortlist_k: int = Form(4),
    ) -> dict[str, Any]:
        effective_repo_root = _resolve_repo_root(repo_root)
        try:
            pr_json_text = (await pr_json_file.read()).decode("utf-8")
            pr_diff_text = (await pr_diff_file.read()).decode("utf-8")
            payload = json.loads(pr_json_text)
            case = load_review_case_from_payload(
                payload,
                pr_diff_text,
                mode=mode,
                source_json_path=f"upload://{pr_json_file.filename or 'review.json'}",
                source_diff_path=f"upload://{pr_diff_file.filename or 'review.diff'}",
            )
            result = run_review_case(
                case,
                repo_root=effective_repo_root,
                max_findings=max_findings,
                enable_leansearch=enable_leansearch,
                deep_review_mode=deep_review_mode,
                deep_review_model=review_model,
                deep_review_base_url=review_base_url,
                deep_review_reasoning_effort=review_reasoning_effort,
                include_evaluation=include_evaluation,
                evaluation_mode=evaluation_mode,
                line_window=line_window,
                judge_model=judge_model,
                judge_base_url=judge_base_url,
                judge_reasoning_effort=judge_reasoning_effort,
                judge_shortlist_k=judge_shortlist_k,
            )
        except json.JSONDecodeError as exc:
            raise HTTPException(status_code=400, detail=f"invalid PR JSON payload: {exc}") from exc
        except RuntimeError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return _response_from_result(
            input_kind="pr-files",
            request={
                "repo_root": repo_root,
                "mode": mode,
                "max_findings": max_findings,
                "enable_leansearch": enable_leansearch,
                "deep_review_mode": deep_review_mode,
                "review_model": review_model,
                "review_base_url": review_base_url,
                "review_reasoning_effort": review_reasoning_effort,
                "include_evaluation": include_evaluation,
                "evaluation_mode": evaluation_mode,
                "line_window": line_window,
                "judge_model": judge_model,
                "judge_base_url": judge_base_url,
                "judge_reasoning_effort": judge_reasoning_effort,
                "judge_shortlist_k": judge_shortlist_k,
                "pr_json_filename": pr_json_file.filename,
                "pr_diff_filename": pr_diff_file.filename,
            },
            result=result,
        )

    @app.post("/v1/review/code", response_model=ReviewResponse)
    def review_code(request: CodeReviewRequest) -> dict[str, Any]:
        effective_repo_root = _resolve_repo_root(request.repo_root)
        try:
            case = build_inline_review_case(
                code=request.code,
                file_path=request.file_path,
                title=request.title,
                body=request.body,
                imports=request.imports,
                prefix=request.prefix,
                suffix=request.suffix,
                mode=request.mode,
            )
            result = run_review_case(
                case,
                repo_root=effective_repo_root,
                max_findings=request.max_findings,
                enable_leansearch=request.enable_leansearch,
                deep_review_mode=request.deep_review_mode,
                deep_review_model=request.review_model,
                deep_review_base_url=request.review_base_url,
                deep_review_reasoning_effort=request.review_reasoning_effort,
                include_evaluation=request.include_evaluation,
                evaluation_mode=request.evaluation_mode,
                line_window=request.line_window,
                judge_model=request.judge_model,
                judge_base_url=request.judge_base_url,
                judge_reasoning_effort=request.judge_reasoning_effort,
                judge_shortlist_k=request.judge_shortlist_k,
            )
        except RuntimeError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return _response_from_result(
            input_kind="code",
            request=_review_options_from_model(request),
            result=result,
        )

    @app.post("/v1/review/code-file", response_model=ReviewResponse)
    async def review_code_file(
        code_file: UploadFile = File(...),
        repo_root: str | None = Form(None),
        file_path: str | None = Form(None),
        title: str = Form("Inline Lean file review"),
        body: str = Form(""),
        imports: str = Form(""),
        prefix: str = Form(""),
        suffix: str = Form(""),
        mode: str = Form("inline"),
        max_findings: int = Form(12),
        enable_leansearch: bool = Form(True),
        deep_review_mode: str = Form("hybrid"),
        review_model: str | None = Form(None),
        review_base_url: str | None = Form(None),
        review_reasoning_effort: str | None = Form(None),
        include_evaluation: bool = Form(False),
        evaluation_mode: str = Form("heuristic"),
        line_window: int = Form(25),
        judge_model: str | None = Form(None),
        judge_base_url: str | None = Form(None),
        judge_reasoning_effort: str | None = Form(None),
        judge_shortlist_k: int = Form(4),
    ) -> dict[str, Any]:
        effective_repo_root = _resolve_repo_root(repo_root)
        try:
            code = (await code_file.read()).decode("utf-8")
            resolved_file_path = file_path or code_file.filename or "InlineReview.lean"
            imports_list = [item.strip() for item in imports.split(",") if item.strip()]
            case = build_inline_review_case(
                code=code,
                file_path=resolved_file_path,
                title=title,
                body=body,
                imports=imports_list,
                prefix=prefix,
                suffix=suffix,
                mode=mode,
            )
            result = run_review_case(
                case,
                repo_root=effective_repo_root,
                max_findings=max_findings,
                enable_leansearch=enable_leansearch,
                deep_review_mode=deep_review_mode,
                deep_review_model=review_model,
                deep_review_base_url=review_base_url,
                deep_review_reasoning_effort=review_reasoning_effort,
                include_evaluation=include_evaluation,
                evaluation_mode=evaluation_mode,
                line_window=line_window,
                judge_model=judge_model,
                judge_base_url=judge_base_url,
                judge_reasoning_effort=judge_reasoning_effort,
                judge_shortlist_k=judge_shortlist_k,
            )
        except RuntimeError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return _response_from_result(
            input_kind="code-file",
            request={
                "repo_root": repo_root,
                "file_path": file_path,
                "title": title,
                "body": body,
                "imports": imports_list,
                "prefix": prefix,
                "suffix": suffix,
                "mode": mode,
                "max_findings": max_findings,
                "enable_leansearch": enable_leansearch,
                "deep_review_mode": deep_review_mode,
                "review_model": review_model,
                "review_base_url": review_base_url,
                "review_reasoning_effort": review_reasoning_effort,
                "include_evaluation": include_evaluation,
                "evaluation_mode": evaluation_mode,
                "line_window": line_window,
                "judge_model": judge_model,
                "judge_base_url": judge_base_url,
                "judge_reasoning_effort": judge_reasoning_effort,
                "judge_shortlist_k": judge_shortlist_k,
                "code_filename": code_file.filename,
            },
            result=result,
        )

    return app


app = create_app()
