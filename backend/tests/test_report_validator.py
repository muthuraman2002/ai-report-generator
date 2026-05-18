from app.core.config import Settings
from app.services.reports.validator import AggregationValidator


def test_validator_injects_tenant_and_blocks_out():
    validator = AggregationValidator(Settings())
    result = validator.validate("tenant-a", [{"$match": {"status": "open"}}, {"$out": "x"}], 50)
    assert not result.valid
    assert result.sanitized_pipeline[0] == {"$match": {"tenant_id": "tenant-a"}}
    assert any("$out" in error for error in result.errors)
