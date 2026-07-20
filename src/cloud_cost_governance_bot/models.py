from dataclasses import dataclass


@dataclass(frozen=True)
class CloudResource:
    provider: str
    resource_id: str
    name: str
    resource_type: str
    region: str
    owner: str
    cost_center: str
    environment: str
    monthly_cost: float
    monthly_budget: float
    last_seen_days: int
    public_access: bool


@dataclass(frozen=True)
class Finding:
    severity: str
    provider: str
    resource_id: str
    resource_name: str
    category: str
    message: str
    recommendation: str
