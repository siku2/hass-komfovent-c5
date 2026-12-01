from unittest.mock import AsyncMock

import pytest
from komfovent_c5.api.monitoring import (
    CountersEfficienciesConfiguration,
    MonitoringStateBlock2,
)
from komfovent_c5.api.service import DigitalFilterInputs, Service


def _make_block2_registers(
    *,
    config_flags: int,
    outdoor_impurity: int,
    extract_impurity: int,
) -> list[int]:
    return [
        config_flags,  # 2200: efficiencies_configuration
        80,  # 2201: heat_exchanger_thermal_efficiency
        50,  # 2202: energy_saving
        0,  # 2203: heat_exchanger_recovery (hi)
        1200,  # 2204: heat_exchanger_recovery (lo)
        125,  # 2205: supply_sfp
        130,  # 2206: exhaust_sfp
        outdoor_impurity,  # 2207: outdoor_air_filter_impurity_level
        extract_impurity,  # 2208: exhaust_air_filter_impurity_level
        0,  # 2209: air_heater_operation_hours (hi)
        10,  # 2210: air_heater_operation_hours (lo)
        0,  # 2211: supply_fan_operation_hours_or_kwh (hi)
        20,  # 2212: supply_fan_operation_hours_or_kwh (lo)
        0,  # 2213: exhaust_fan_operation_hours_or_kwh (hi)
        30,  # 2214: exhaust_fan_operation_hours_or_kwh (lo)
        100,  # 2215: supply_fan_power
        95,  # 2216: exhaust_fan_power
        0,  # 2217: active_functions
        0,  # 2218: air_cooler_operation_hours (hi)
        0,  # 2219: air_cooler_operation_hours (lo)
        0,  # 2220: heat_exchanger_operation_kwh (hi)
        500,  # 2221: heat_exchanger_operation_kwh (lo)
        0,  # 2222: air_heater_operation_kwh (hi)
        40,  # 2223: air_heater_operation_kwh (lo)
    ]


def test_filter_impurity_available():
    flags = (
        CountersEfficienciesConfiguration.OUTDOOR_FILTER
        | CountersEfficienciesConfiguration.EXTRACT_FILTER
    )
    regs = _make_block2_registers(
        config_flags=int(flags),
        outdoor_impurity=34,
        extract_impurity=82,
    )
    state = MonitoringStateBlock2.consume_from_registers(iter(regs))
    assert state.outdoor_air_filter_impurity_level == 34
    assert state.exhaust_air_filter_impurity_level == 82


def test_filter_impurity_unavailable_when_flag_unset():
    regs = _make_block2_registers(
        config_flags=int(CountersEfficienciesConfiguration.HX_EFFICIENCY),
        outdoor_impurity=0,
        extract_impurity=0,
    )
    state = MonitoringStateBlock2.consume_from_registers(iter(regs))
    assert state.outdoor_air_filter_impurity_level is None
    assert state.exhaust_air_filter_impurity_level is None


def test_filter_impurity_unavailable_when_out_of_range():
    flags = (
        CountersEfficienciesConfiguration.OUTDOOR_FILTER
        | CountersEfficienciesConfiguration.EXTRACT_FILTER
    )
    regs = _make_block2_registers(
        config_flags=int(flags),
        outdoor_impurity=0xFF,
        extract_impurity=101,
    )
    state = MonitoringStateBlock2.consume_from_registers(iter(regs))
    assert state.outdoor_air_filter_impurity_level is None
    assert state.exhaust_air_filter_impurity_level is None


@pytest.mark.asyncio
async def test_read_digital_filter_inputs():
    mock_client = AsyncMock()
    mock_client.read_many_u16 = AsyncMock(return_value=[1, 0])

    service = Service(mock_client)
    result = await service.read_digital_filter_inputs()

    mock_client.read_many_u16.assert_awaited_once_with(2851, 2)
    assert result == DigitalFilterInputs(
        outdoor_filter_dirty=True,
        extract_filter_dirty=False,
    )
