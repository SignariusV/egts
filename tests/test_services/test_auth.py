"""Тесты для сервиса авторизации."""

import pytest

from egts.services.auth import (
    AuthService,
    RecordResponse,
    TermIdentity,
    ModuleData,
    VehicleData,
    AuthParams,
    AuthInfo,
    ServiceInfo,
    ResultCodeSubrecord,
)
from egts.constants import ServiceType, ServiceState


class TestRecordResponse:
    """Тесты RecordResponse."""

    def test_pack_unpack(self):
        """Тест round-trip."""
        sr = RecordResponse(crn=5, rst=2)
        packed = sr.pack()
        unpacked, _ = RecordResponse.unpack(packed)
        assert unpacked.crn == 5
        assert unpacked.rst == 2


class TestTermIdentity:
    """Тесты TermIdentity."""

    def test_pack_unpack_basic(self):
        """Тест без опциональных полей."""
        sr = TermIdentity(tid=12345, flags=0)
        packed = sr.pack()
        unpacked, _ = TermIdentity.unpack(packed)
        assert unpacked.tid == 12345
        assert unpacked.flags == 0

    def test_pack_unpack_with_imei(self):
        """Тест с IMEI."""
        sr = TermIdentity(
            tid=12345,
            flags=TermIdentity.FLAG_IMEI,
            imei="123456789012345",
        )
        packed = sr.pack()
        unpacked, _ = TermIdentity.unpack(packed)
        assert unpacked.imei == "123456789012345"

    def test_pack_unpack_with_imsi(self):
        """Тест с IMSI."""
        sr = TermIdentity(
            tid=12345,
            flags=TermIdentity.FLAG_IMSI,
            imsi="1234567890123456",
        )
        packed = sr.pack()
        unpacked, _ = TermIdentity.unpack(packed)
        assert unpacked.imsi == "1234567890123456"

    def test_pack_unpack_with_all_fields(self):
        """Тест со всеми полями."""
        sr = TermIdentity(
            tid=99999,
            flags=(
                TermIdentity.FLAG_HDID
                | TermIdentity.FLAG_IMEI
                | TermIdentity.FLAG_IMSI
                | TermIdentity.FLAG_LNGC
                | TermIdentity.FLAG_NID
                | TermIdentity.FLAG_BS
                | TermIdentity.FLAG_MSISDN
            ),
            hdid=100,
            imei="354123456789012",
            imsi="2500123456789012",
            lngc="rus",
            nid=b"\x02\x50\x01",  # MCC=0x0250 (250), MNC=0x01
            bs=1024,
            msisdn="79001234567",
        )
        packed = sr.pack()
        unpacked, _ = TermIdentity.unpack(packed)
        assert unpacked.tid == 99999
        assert unpacked.imei == "354123456789012"
        assert unpacked.imsi == "2500123456789012"
        assert unpacked.lngc == "rus"
        assert unpacked.nid == b"\x02\x50\x01"
        assert unpacked.bs == 1024
        assert unpacked.msisdn == "79001234567"


class TestModuleData:
    """Тесты ModuleData."""

    def test_pack_unpack(self):
        """Тест round-trip."""
        sr = ModuleData(
            mt=1,
            vid=123,
            fwv=100,
            swv=200,
            md=10,
            st=0,
            srn="SN12345",
            dscr="Test Module",
        )
        packed = sr.pack()
        unpacked, _ = ModuleData.unpack(packed)
        assert unpacked.mt == 1
        assert unpacked.vid == 123
        assert unpacked.fwv == 100
        assert unpacked.swv == 200
        assert unpacked.md == 10
        assert unpacked.st == 0
        assert unpacked.srn == "SN12345"
        assert unpacked.dscr == "Test Module"


class TestVehicleData:
    """Тесты VehicleData."""

    def test_pack_unpack(self):
        """Тест round-trip."""
        sr = VehicleData(vin="WVWZZZ3CZWE123456", vht=1, vpst=0x01)
        packed = sr.pack()
        unpacked, _ = VehicleData.unpack(packed)
        assert unpacked.vin == "WVWZZZ3CZWE123456"
        assert unpacked.vht == 1
        assert unpacked.vpst == 0x01

    def test_padded_vin(self):
        """Тест VIN дополняется нулями."""
        sr = VehicleData(vin="SHORT", vht=0, vpst=0)
        packed = sr.pack()
        # SRT(2) + SRL(2) + VIN(17) + VHT(4) + VPST(4) = 29
        assert len(packed) == 29


class TestAuthParams:
    """Тесты AuthParams."""

    def test_pack_unpack(self):
        """Тест round-trip без TL."""
        sr = AuthParams(fv=256, sv=512, md=10)
        packed = sr.pack()
        unpacked, _ = AuthParams.unpack(packed)
        assert unpacked.fv == 256
        assert unpacked.sv == 512
        assert unpacked.md == 10
        assert unpacked.tl is None

    def test_pack_unpack_with_tl(self):
        """Тест round-trip с TL."""
        sr = AuthParams(fv=256, sv=512, md=10, tl=30)
        packed = sr.pack()
        unpacked, _ = AuthParams.unpack(packed)
        assert unpacked.fv == 256
        assert unpacked.sv == 512
        assert unpacked.md == 10
        assert unpacked.tl == 30


class TestAuthInfo:
    """Тесты AuthInfo."""

    def test_pack_unpack(self):
        """Тест round-trip."""
        sr = AuthInfo(unm="testuser", upsw="secret123")
        packed = sr.pack()
        unpacked, _ = AuthInfo.unpack(packed)
        assert unpacked.unm == "testuser"
        assert unpacked.upsw == "secret123"
        assert unpacked.ss is None

    def test_pack_unpack_with_ss(self):
        """Тест с SS."""
        sr = AuthInfo(unm="user", upsw="pass", ss="server-seq-1")
        packed = sr.pack()
        unpacked, _ = AuthInfo.unpack(packed)
        assert unpacked.unm == "user"
        assert unpacked.upsw == "pass"
        assert unpacked.ss == "server-seq-1"


class TestServiceInfo:
    """Тесты ServiceInfo."""

    def test_pack_unpack(self):
        """Тест round-trip."""
        srvp = ServiceInfo.SRVA | 0x00  # Запрашиваемый, наивысший приоритет
        sr = ServiceInfo(
            st=ServiceType.EGTS_TELEDATA_SERVICE,
            ss=ServiceState.EGTS_SST_IN_SERVICE,
            srvp=srvp,
        )
        packed = sr.pack()
        unpacked, _ = ServiceInfo.unpack(packed)
        assert unpacked.st == ServiceType.EGTS_TELEDATA_SERVICE
        assert unpacked.ss == ServiceState.EGTS_SST_IN_SERVICE
        assert unpacked.srvp == srvp


class TestResultCodeSubrecord:
    """Тесты ResultCodeSubrecord."""

    def test_pack_unpack(self):
        """Тест round-trip."""
        sr = ResultCodeSubrecord(result_code=0)
        packed = sr.pack()
        unpacked, _ = ResultCodeSubrecord.unpack(packed)
        assert unpacked.result_code == 0


class TestAuthService:
    """Тесты AuthService."""

    def test_service_type(self):
        """Тест типа сервиса."""
        service = AuthService()
        assert service.SERVICE_TYPE == ServiceType.EGTS_AUTH_SERVICE

    def test_create_record(self):
        """Тест создания записи."""
        service = AuthService()
        subrecords = [
            TermIdentity(tid=12345, flags=0),
            VehicleData(vin="WVWZZZ3CZWE123456", vht=1, vpst=0x01),
        ]
        record = service.create_record(subrecords, rn=1)
        assert record.sst == ServiceType.EGTS_AUTH_SERVICE
        assert record.rst == ServiceType.EGTS_AUTH_SERVICE

    def test_parse_record(self):
        """Тест разбора записи."""
        service = AuthService()
        subrecords = [
            RecordResponse(crn=1, rst=2),
            ResultCodeSubrecord(result_code=0),
        ]
        record = service.create_record(subrecords, rn=1)
        parsed = service.parse_record(record)
        assert len(parsed) == 2
        assert isinstance(parsed[0], RecordResponse)
        assert isinstance(parsed[1], ResultCodeSubrecord)
