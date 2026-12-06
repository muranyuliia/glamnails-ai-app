from app.domain.models import ManicureStyle, NailLength, Occasion, RecommendationInput
from app.infrastructure.pricing import price_calculator


def _inp(length=NailLength.MEDIUM, removal=False):
    return RecommendationInput("тест", length, removal, Occasion.EVERYDAY)


def test_base_price_without_surcharges():
    est = price_calculator.calculate(_inp(NailLength.SHORT), ManicureStyle.CLASSIC)
    assert est.price_uah == 450
    assert est.duration_minutes == 60


def test_length_and_removal_increase_price_and_time():
    est = price_calculator.calculate(_inp(NailLength.LONG, True), ManicureStyle.CLASSIC)
    assert est.price_uah == 450 + 160 + 100
    assert est.duration_minutes == 60 + 20 + 15


def test_complex_style_is_more_expensive_than_simple():
    simple = price_calculator.calculate(_inp(), ManicureStyle.CLASSIC)
    complex_ = price_calculator.calculate(_inp(), ManicureStyle.BRIGHT_ART)
    assert complex_.price_uah > simple.price_uah
    assert complex_.duration_minutes > simple.duration_minutes


def test_breakdown_sums_to_total():
    est = price_calculator.calculate(_inp(NailLength.LONG, True), ManicureStyle.FRENCH)
    assert sum(est.breakdown.values()) == est.price_uah
