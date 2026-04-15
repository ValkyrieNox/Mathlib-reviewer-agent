"""LeanSearch integration for reviewer support retrieval."""

from __future__ import annotations

from dataclasses import dataclass

import requests

from .models import SemanticSearchHit


DEFAULT_BASE_URL = "https://leansearch.net"


@dataclass(slots=True)
class LeanSearchClient:
    base_url: str = DEFAULT_BASE_URL
    timeout_seconds: int = 20

    def _post(self, endpoint: str, payload: object) -> requests.Response:
        return requests.post(
            f"{self.base_url.rstrip('/')}/{endpoint}",
            json=payload,
            timeout=self.timeout_seconds,
            headers={"Content-Type": "application/json", "Accept": "application/json"},
        )

    def search(
        self,
        query: str,
        *,
        num_results: int = 5,
        module_filter: str | None = None,
        name_filter: str | None = None,
    ) -> list[SemanticSearchHit]:
        """Run a LeanSearch semantic search query."""
        effective_query = query
        if module_filter:
            effective_query = f"$m:{module_filter} {effective_query}"
        if name_filter:
            effective_query = f"$n:{name_filter} {effective_query}"
        response = self._post("search", {"query": [effective_query], "num_results": num_results})
        response.raise_for_status()
        payload = response.json()
        hits: list[SemanticSearchHit] = []
        for query_results in payload:
            for item in query_results:
                result = item.get("result", {})
                hits.append(
                    SemanticSearchHit(
                        query=query,
                        full_name=".".join(result.get("name", [])),
                        full_module_name=".".join(result.get("module_name", [])),
                        kind=str(result.get("kind") or ""),
                        signature=str(result.get("signature") or ""),
                        type_signature=str(result.get("type") or ""),
                        informal_name=str(result.get("informal_name") or ""),
                        informal_description=str(result.get("informal_description") or ""),
                        distance=float(item.get("distance") or 0.0),
                    )
                )
        return hits

    def augment(self, query: str) -> str:
        """Use LeanSearch augmentation to expand a natural-language query."""
        response = self._post("augment", query)
        response.raise_for_status()
        payload = response.json()
        return str(payload)

    def search_with_augmentation(self, query: str, *, num_results: int = 5) -> tuple[str, list[SemanticSearchHit]]:
        """Augment a query and search with the augmented formulation."""
        augmented = self.augment(query)
        return augmented, self.search(augmented, num_results=num_results)
