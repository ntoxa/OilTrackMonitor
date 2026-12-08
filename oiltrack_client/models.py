"""Модели Sunp API, сгенерированные из swagger.json.

JSON-имена полей сохранены без изменений (camelCase), чтобы объекты
можно было напрямую преобразовывать в payload API.

Python 3.10+. Сторонние зависимости не требуются.
"""
from __future__ import annotations

from dataclasses import dataclass, fields
from datetime import datetime
from enum import Enum
from typing import Any, TypeVar, get_args, get_origin, get_type_hints, Union
from types import UnionType


T = TypeVar("T")


def _convert_value(value: Any, target_type: Any) -> Any:
    """Рекурсивно преобразует значение JSON в тип поля модели."""
    if value is None or target_type is Any:
        return value

    origin = get_origin(target_type)
    args = get_args(target_type)

    if origin in (Union, UnionType):
        non_none = [arg for arg in args if arg is not type(None)]
        if not non_none:
            return value
        return _convert_value(value, non_none[0])

    if origin is list:
        item_type = args[0] if args else Any
        return [_convert_value(item, item_type) for item in value]

    if isinstance(target_type, type) and issubclass(target_type, Enum):
        return target_type(value)

    if isinstance(target_type, type) and hasattr(target_type, "from_dict"):
        return target_type.from_dict(value)

    if target_type is datetime and isinstance(value, str):
        return datetime.fromisoformat(value.replace("Z", "+00:00"))

    return value


def _serialize_value(value: Any) -> Any:
    """Рекурсивно преобразует модель в JSON-совместимые значения."""
    if value is None:
        return None
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, datetime):
        return value.isoformat()
    if hasattr(value, "to_dict"):
        return value.to_dict()
    if isinstance(value, list):
        return [_serialize_value(item) for item in value]
    if isinstance(value, dict):
        return {key: _serialize_value(item) for key, item in value.items()}
    return value


class ApiModel:
    """Базовый класс моделей API."""

    @classmethod
    def from_dict(cls: type[T], data: dict[str, Any] | None) -> T | None:
        if data is None:
            return None
        hints = get_type_hints(cls)
        values = {}
        for field_info in fields(cls):
            if field_info.name in data:
                values[field_info.name] = _convert_value(
                    data[field_info.name], hints.get(field_info.name, Any)
                )
        return cls(**values)

    def to_dict(self) -> dict[str, Any]:
        result = {}
        for field_info in fields(self):
            value = getattr(self, field_info.name)
            if value is not None:
                result[field_info.name] = _serialize_value(value)
        return result



@dataclass(kw_only=True)
class CreateEntityResponseBody(ApiModel):
    success: bool
    error: str | None = None
    entityId: int | None = None

@dataclass(kw_only=True)
class ResponseBodyBase(ApiModel):
    success: bool
    error: str | None = None

@dataclass(kw_only=True)
class CreateApplicantRequestBody(ApiModel):
    requestGuid: str
    bin: str
    name: str

@dataclass(kw_only=True)
class RequestBodyBase(ApiModel):
    requestGuid: str

@dataclass(kw_only=True)
class CreateObjectRequestBody(ApiModel):
    requestGuid: str
    applicantId: int
    name: str
    objectType: ObjectsType

class ObjectsType(str, Enum):
    PetrolStation = 'PetrolStation'
    Refinery = 'Refinery'
    RefineryLow = 'RefineryLow'
    OilBase = 'OilBase'

@dataclass(kw_only=True)
class CreateTankRequestBody(ApiModel):
    requestGuid: str
    objectId: int
    name: str
    oilProductType: OilProductType

class OilProductType(str, Enum):
    AI76 = 'AI76'
    AI80 = 'AI80'
    AI80K2 = 'AI80K2'
    AI80K3 = 'AI80K3'
    AI80K4 = 'AI80K4'
    AI80K5 = 'AI80K5'
    AI91 = 'AI91'
    AI91K2 = 'AI91K2'
    AI91K3 = 'AI91K3'
    AI91K4 = 'AI91K4'
    AI91K5 = 'AI91K5'
    AI92 = 'AI92'
    AI92K2 = 'AI92K2'
    AI92K3 = 'AI92K3'
    AI92K4 = 'AI92K4'
    AI92K5 = 'AI92K5'
    AI92PRIME = 'AI92PRIME'
    AI93 = 'AI93'
    AI93K2 = 'AI93K2'
    AI93K3 = 'AI93K3'
    AI93K4 = 'AI93K4'
    AI93K5 = 'AI93K5'
    AI95 = 'AI95'
    AI95K2 = 'AI95K2'
    AI95K3 = 'AI95K3'
    AI95K4 = 'AI95K4'
    AI95K5 = 'AI95K5'
    AI95PREMIUM = 'AI95PREMIUM'
    AI95PRIME = 'AI95PRIME'
    G95 = 'G95'
    AI96 = 'AI96'
    AI96K2 = 'AI96K2'
    AI96K3 = 'AI96K3'
    AI96K4 = 'AI96K4'
    AI96K5 = 'AI96K5'
    AI98 = 'AI98'
    AI98K2 = 'AI98K2'
    AI98K3 = 'AI98K3'
    AI98K4 = 'AI98K4'
    AI98K5 = 'AI98K5'
    AI98SUPER = 'AI98SUPER'
    AI98PRIME = 'AI98PRIME'
    AI100 = 'AI100'
    G100 = 'G100'
    DT = 'DT'
    DTZ = 'DTZ'
    DTZK2 = 'DTZK2'
    DTZK3 = 'DTZK3'
    DTZK4 = 'DTZK4'
    DTZK5 = 'DTZK5'
    DTZPRIME = 'DTZPRIME'
    DTL = 'DTL'
    DTLK2 = 'DTLK2'
    DTLK3 = 'DTLK3'
    DTLK4 = 'DTLK4'
    DTLK5 = 'DTLK5'
    DTLPRIME = 'DTLPRIME'
    DTA = 'DTA'
    DTAK2 = 'DTAK2'
    DTAK3 = 'DTAK3'
    DTAK4 = 'DTAK4'
    DTAK5 = 'DTAK5'
    DTE = 'DTE'
    DTEK2 = 'DTEK2'
    DTEK3 = 'DTEK3'
    DTEK4 = 'DTEK4'
    DTEK5 = 'DTEK5'
    Benzanol92 = 'Benzanol92'
    Benzanol95 = 'Benzanol95'
    Benzanol98 = 'Benzanol98'
    DTXP = 'DTXP'
    DTM = 'DTM'
    M100 = 'M100'
    ZM40 = 'ZM40'
    ZM100 = 'ZM100'
    TS1 = 'TS1'
    JETFUEL = 'JETFUEL'
    PTB = 'PTB'
    HYDRAZINE = 'HYDRAZINE'
    NPD = 'NPD'
    DISTILLYAT = 'DISTILLYAT'
    UNKNOWN = 'UNKNOWN'
    NEFRAS = 'NEFRAS'
    KotToplivo = 'KotToplivo'
    KomponentVisokooktanBenz = 'KomponentVisokooktanBenz'
    Riformat = 'Riformat'
    BazaRT = 'BazaRT'
    LegkiGazoilKrekinga = 'LegkiGazoilKrekinga'
    StKatalizat = 'StKatalizat'
    GOBenzKK = 'GOBenzKK'
    NaftaKrekinga = 'NaftaKrekinga'
    Fr180_350 = 'Fr180_350'
    Fr60_250 = 'Fr60_250'
    KomponentAI92StKat = 'KomponentAI92StKat'

@dataclass(kw_only=True)
class CreateDeviceRequestBody(ApiModel):
    requestGuid: str
    objectId: int
    name: str
    deviceType: DeviceType

class DeviceType(str, Enum):
    Undefined = 'Undefined'
    FlowmeterOutputAvto = 'FlowmeterOutputAvto'
    FlowmeterOutputZhd = 'FlowmeterOutputZhd'
    FlowmeterOutputTube = 'FlowmeterOutputTube'
    FlowmeterInputAvto = 'FlowmeterInputAvto'
    FlowmeterInputZhd = 'FlowmeterInputZhd'
    FlowmeterInputTube = 'FlowmeterInputTube'
    ElectronicScale = 'ElectronicScale'
    Transfer = 'Transfer'

@dataclass(kw_only=True)
class CreateElectronicScaleRequestBody(ApiModel):
    requestGuid: str
    objectId: int
    name: str

@dataclass(kw_only=True)
class GenerateTokenResponseBody(ApiModel):
    success: bool
    error: str | None = None
    token: str

@dataclass(kw_only=True)
class GenerateTokenRequest(ApiModel):
    requestGuid: str
    applicantBin: str
    applicantId: int

@dataclass(kw_only=True)
class SendFlowmeterIndicatorsRequestBody(ApiModel):
    requestGuid: str
    packageId: str
    flowmetersMeasurements: list[FlowmeterMeasurements]

@dataclass(kw_only=True)
class FlowmeterMeasurements(ApiModel):
    flowmeterId: int
    measurements: list[FlowmeterMeasurementData]

@dataclass(kw_only=True)
class FlowmeterMeasurementData(ApiModel):
    measurementDate: datetime
    totalMass: float
    flowMass: float
    massUnitType: MassUnitType | None = None
    totalVolume: float
    volumeUnitType: VolumeUnitType | None = None
    currentDensity: float
    currentTemperature: float
    oilProductType: OilProductType | None = None
    operationType: FlowmeterOperationType
    sourceTankId: int
    renterXin: str

class MassUnitType(str, Enum):
    Kilogram = 'Kilogram'
    Quintal = 'Quintal'
    Ton = 'Ton'

class VolumeUnitType(str, Enum):
    CubicMeter = 'CubicMeter'
    CubicCentimeter = 'CubicCentimeter'
    CubicDecimeter = 'CubicDecimeter'

class FlowmeterOperationType(str, Enum):
    Undefined = 'Undefined'
    Filling = 'Filling'
    FillingRenter = 'FillingRenter'
    RefundDefective = 'RefundDefective'
    Refund = 'Refund'
    InternalDisplacement = 'InternalDisplacement'
    Incoming = 'Incoming'

@dataclass(kw_only=True)
class PackageRequestBody(ApiModel):
    requestGuid: str
    packageId: str

@dataclass(kw_only=True)
class SendElectronicScaleRequestBody(ApiModel):
    requestGuid: str
    packageId: str
    electronicScaleDatas: list[ElectronicScaleDatas]

@dataclass(kw_only=True)
class ElectronicScaleDatas(ApiModel):
    electronicScaleId: int
    measurements: list[ElectronicScaleData]

@dataclass(kw_only=True)
class ElectronicScaleData(ApiModel):
    cisternNumber: str
    routeNumber: str
    massEmpty: float
    measurementDateTimeEmpty: datetime
    massFull: float
    measurementDateTimeFull: datetime
    massDifference: float
    massUnitType: MassUnitType | None = None
    oilProductType: OilProductType | None = None

@dataclass(kw_only=True)
class GetApplicantDataResponseBody(ApiModel):
    success: bool
    error: str | None = None
    applicantData: CollectedApplicantData | None = None

@dataclass(kw_only=True)
class CollectedApplicantData(ApiModel):
    applicantId: int
    applicantBin: str
    applicantName: str
    isCabinetPayed: bool
    objects: list[CollectedApplicantObject]
    tokenNonce: str
    momento: datetime

@dataclass(kw_only=True)
class CollectedApplicantObject(ApiModel):
    objectId: int
    objectType: ObjectsType
    objectName: str
    objectStatus: str
    # Годовая оплата за объект прошла. За объект платят только нефтебазы, у остальных типов всегда false.
    isObjectPaid: bool
    tanks: list[CollectedApplicantTankData]
    devices: list[CollectedApplicantDeviceData]
    electronicScales: list[CollectedApplicantElectronicScaleData]
    cameras: list[CollectedApplicantCameraData]
    columns: list[CollectedApplicantColumnData]
    isUnderRepair: bool
    isDeactivatedByMonitor: bool
    # Объект виден субъекту, но данные по нему не принимаем (ремонт, деактивация мониторщиком)
    isDataTransferBlocked: bool

@dataclass(kw_only=True)
class CollectedApplicantTankData(ApiModel):
    objectId: int
    objectType: ObjectsType
    tankId: int
    tankName: str
    tankStatus: str
    tankApiStatus: str
    tankVolume: float
    tankCurrentVolume: float
    oilProductType: str
    lastConnectionTime: datetime | None = None
    # Годовая оплата резервуара (как датчика) прошла. Платят только за резервуары НПЗ/мини-НПЗ.
    isPaid: bool
    isUnderRepair: bool

@dataclass(kw_only=True)
class CollectedApplicantDeviceData(ApiModel):
    objectId: int
    objectType: ObjectsType
    deviceId: int
    deviceName: str
    deviceType: DeviceType
    deviceStatus: str
    # Годовая оплата датчика прошла. Платят только за датчики НПЗ/мини-НПЗ.
    isPaid: bool

@dataclass(kw_only=True)
class CollectedApplicantElectronicScaleData(ApiModel):
    objectId: int
    electronicScaleId: int
    name: str
    status: str

@dataclass(kw_only=True)
class CollectedApplicantCameraData(ApiModel):
    objectId: int
    cameraId: int
    cameraName: str
    cameraStatus: str

@dataclass(kw_only=True)
class CollectedApplicantColumnData(ApiModel):
    objectId: int
    columnId: int
    number: str
    columnStatus: str

@dataclass(kw_only=True)
class GetPackageStatusResponseBody(ApiModel):
    success: bool
    error: str | None = None
    # Статус обработки пакета данных
    packageProcessingStatus: PackageProcessingStatus | None = None

class PackageProcessingStatus(str, Enum):
    Pending = 'Pending'
    Error = 'Error'
    Success = 'Success'
    Deleted = 'Deleted'

@dataclass(kw_only=True)
class GetPackagesStatusResponseBody(ApiModel):
    success: bool
    error: str | None = None
    # Статусы обработки пакетов данных
    result: list[PackageIdWithStatus] | None = None

@dataclass(kw_only=True)
class PackageIdWithStatus(ApiModel):
    # Идентификатор пакета
    packageId: str
    # Статус обработки пакета
    packageProcessingStatus: PackageProcessingStatus
    # Текст ошибки, если пакет не обработан (статус Error)
    error: str | None = None

@dataclass(kw_only=True)
class PackagesRequestBody(ApiModel):
    requestGuid: str
    packageIds: list[str]

@dataclass(kw_only=True)
class RefItem(ApiModel):
    code: str | None = None
    text: str | None = None

@dataclass(kw_only=True)
class SendTankIndicatorsRequestBody(ApiModel):
    requestGuid: str
    packageId: str
    tanksMeasurements: list[TankMeasurements]

@dataclass(kw_only=True)
class TankMeasurements(ApiModel):
    tankId: int
    measurements: list[TankMeasurementData]

@dataclass(kw_only=True)
class TankMeasurementData(ApiModel):
    measurementDate: datetime
    mass: float
    massUnitType: MassUnitType | None = None
    volume: float
    volumeUnitType: VolumeUnitType | None = None
    level: float
    levelUnitType: LevelUnitType | None = None
    density: float
    temperature: float
    oilProductType: OilProductType | None = None

class LevelUnitType(str, Enum):
    Millimeter = 'Millimeter'
    Centimeter = 'Centimeter'
    Meter = 'Meter'

@dataclass(kw_only=True)
class SendTankTransfersRequestBody(ApiModel):
    requestGuid: str
    packageId: str
    tanksTransfers: list[TankTransfers]

@dataclass(kw_only=True)
class TankTransfers(ApiModel):
    tankId: int
    transfers: list[TankTransferData]

@dataclass(kw_only=True)
class TankTransferData(ApiModel):
    startDate: datetime
    endDate: datetime
    levelStart: float
    levelEnd: float
    levelUnitType: LevelUnitType | None = None
    massStart: float
    massEnd: float
    massUnitType: MassUnitType | None = None
    volumeStart: float
    volumeEnd: float
    volumeUnitType: VolumeUnitType | None = None
    operationType: TransferOperationType | None = None
    oilProductType: OilProductType | None = None

class TransferOperationType(str, Enum):
    Income = 'Income'
    Outcome = 'Outcome'

__all__ = [
    'CreateEntityResponseBody',
    'ResponseBodyBase',
    'CreateApplicantRequestBody',
    'RequestBodyBase',
    'CreateObjectRequestBody',
    'ObjectsType',
    'CreateTankRequestBody',
    'OilProductType',
    'CreateDeviceRequestBody',
    'DeviceType',
    'CreateElectronicScaleRequestBody',
    'GenerateTokenResponseBody',
    'GenerateTokenRequest',
    'SendFlowmeterIndicatorsRequestBody',
    'FlowmeterMeasurements',
    'FlowmeterMeasurementData',
    'MassUnitType',
    'VolumeUnitType',
    'FlowmeterOperationType',
    'PackageRequestBody',
    'SendElectronicScaleRequestBody',
    'ElectronicScaleDatas',
    'ElectronicScaleData',
    'GetApplicantDataResponseBody',
    'CollectedApplicantData',
    'CollectedApplicantObject',
    'CollectedApplicantTankData',
    'CollectedApplicantDeviceData',
    'CollectedApplicantElectronicScaleData',
    'CollectedApplicantCameraData',
    'CollectedApplicantColumnData',
    'GetPackageStatusResponseBody',
    'PackageProcessingStatus',
    'GetPackagesStatusResponseBody',
    'PackageIdWithStatus',
    'PackagesRequestBody',
    'RefItem',
    'SendTankIndicatorsRequestBody',
    'TankMeasurements',
    'TankMeasurementData',
    'LevelUnitType',
    'SendTankTransfersRequestBody',
    'TankTransfers',
    'TankTransferData',
    'TransferOperationType',
    'ApiModel',
]
