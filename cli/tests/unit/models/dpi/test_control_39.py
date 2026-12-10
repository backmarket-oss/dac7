from unittest.mock import MagicMock

import pytest

from dac7.models.dpi import DpiBody
from dac7.models.enums import ProdDocSpecType
from dac7.models.enums import TestDocSpecType as _TestDocSpecType


def _check(body: DpiBody) -> None:
    body.check_doc_spec_consistency()  # type: ignore[operator]


class TestControl39:
    def _build_body(
        self,
        platform_ref_id: str,
        seller_doc_type: object,
        seller_ref_id: str,
        seller_corr_ref_id: str | None = None,
    ) -> DpiBody:
        mock_platform = MagicMock()
        mock_platform.doc_spec.doc_ref_id = platform_ref_id

        mock_seller = MagicMock()
        mock_seller.doc_spec.doc_type_indic = seller_doc_type
        mock_seller.doc_spec.doc_ref_id = seller_ref_id
        mock_seller.doc_spec.corr_doc_ref_id = seller_corr_ref_id

        return DpiBody.model_construct(
            platform_operator=mock_platform,
            other_platform_operators=None,
            reportable_sellers=[mock_seller],
        )

    def test_corrected_seller_with_matching_prefix_succeeds(self) -> None:
        body = self._build_body(
            platform_ref_id="OP_2026_123456789_v1",
            seller_doc_type=ProdDocSpecType.DATA_CORRECTED,
            seller_ref_id="OP_2026_123456789_seller1_v2",
            seller_corr_ref_id="OP_2026_123456789_seller1_v1",
        )
        _check(body)

    def test_corrected_seller_with_mismatched_doc_ref_id_fails(self) -> None:
        body = self._build_body(
            platform_ref_id="OP_2026_123456789_v1",
            seller_doc_type=ProdDocSpecType.DATA_CORRECTED,
            seller_ref_id="OP_2026_999999999_seller1_v2",
            seller_corr_ref_id="OP_2026_123456789_seller1_v1",
        )
        with pytest.raises(ValueError, match="DocRefId must be associated"):
            _check(body)

    def test_corrected_seller_with_mismatched_corr_doc_ref_id_fails(self) -> None:
        body = self._build_body(
            platform_ref_id="OP_2026_123456789_v1",
            seller_doc_type=ProdDocSpecType.DATA_CORRECTED,
            seller_ref_id="OP_2026_123456789_seller1_v2",
            seller_corr_ref_id="OP_2026_999999999_seller1_v1",
        )
        with pytest.raises(ValueError, match="CorrDocRefId must refer"):
            _check(body)

    def test_corrected_seller_with_missing_corr_doc_ref_id_fails(self) -> None:
        body = self._build_body(
            platform_ref_id="OP_2026_123456789_v1",
            seller_doc_type=ProdDocSpecType.DATA_CORRECTED,
            seller_ref_id="OP_2026_123456789_seller1_v2",
            seller_corr_ref_id=None,
        )
        with pytest.raises(ValueError, match="CorrDocRefId must refer"):
            _check(body)

    def test_new_seller_not_checked_against_platform_prefix(self) -> None:
        body = self._build_body(
            platform_ref_id="OP_2026_123456789_v1",
            seller_doc_type=ProdDocSpecType.NEW_DATA,
            seller_ref_id="OP_2026_999999999_seller1_v1",
            seller_corr_ref_id=None,
        )
        _check(body)

    def test_test_env_corrected_seller_with_matching_prefix_succeeds(self) -> None:
        body = self._build_body(
            platform_ref_id="OP_2026_123456789_t1_v1",
            seller_doc_type=_TestDocSpecType.DATA_CORRECTED,
            seller_ref_id="OP_2026_123456789_t1_seller1_v2",
            seller_corr_ref_id="OP_2026_123456789_t1_seller1_v1",
        )
        _check(body)

    def test_non_v_format_doc_ref_id_succeeds(self) -> None:
        body = self._build_body(
            platform_ref_id="OP_2026_123456789_init01v001",
            seller_doc_type=ProdDocSpecType.DATA_CORRECTED,
            seller_ref_id="OP_2026_123456789_seller01_init02v002",
            seller_corr_ref_id="OP_2026_123456789_seller01_init01v001",
        )
        _check(body)
