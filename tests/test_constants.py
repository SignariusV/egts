"""
Тесты для модуля констант egts/constants.py.

Проверяют наличие и корректность всех констант из ГОСТ 33465-2015.
"""

import pytest
from enum import IntEnum, IntFlag


class TestPacketType:
    """Тесты для PacketType (таблица 4)."""

    def test_packet_type_exists(self):
        """Проверка существования перечисления PacketType."""
        from egts.constants import PacketType
        assert PacketType is not None

    def test_packet_type_values(self):
        """Проверка значений PacketType."""
        from egts.constants import PacketType
        assert PacketType.EGTS_PT_RESPONSE == 0
        assert PacketType.EGTS_PT_APPDATA == 1
        assert PacketType.EGTS_PT_SIGNED_APPDATA == 2

    def test_packet_type_is_intenum(self):
        """Проверка типа PacketType."""
        from egts.constants import PacketType
        assert issubclass(PacketType, IntEnum)


class TestPriority:
    """Тесты для Priority (таблица 4)."""

    def test_priority_exists(self):
        """Проверка существования перечисления Priority."""
        from egts.constants import Priority
        assert Priority is not None

    def test_priority_values(self):
        """Проверка значений Priority."""
        from egts.constants import Priority
        assert Priority.HIGHEST == 0b00
        assert Priority.HIGH == 0b01
        assert Priority.MEDIUM == 0b10
        assert Priority.LOW == 0b11

    def test_priority_is_intenum(self):
        """Проверка типа Priority."""
        from egts.constants import Priority
        assert issubclass(Priority, IntEnum)


class TestServiceType:
    """Тесты для ServiceType (таблица 16)."""

    def test_service_type_exists(self):
        """Проверка существования перечисления ServiceType."""
        from egts.constants import ServiceType
        assert ServiceType is not None

    def test_service_type_values(self):
        """Проверка значений ServiceType."""
        from egts.constants import ServiceType
        assert ServiceType.EGTS_AUTH_SERVICE == 1
        assert ServiceType.EGTS_TELEDATA_SERVICE == 2
        assert ServiceType.EGTS_COMMANDS_SERVICE == 4
        assert ServiceType.EGTS_FIRMWARE_SERVICE == 9
        assert ServiceType.EGTS_ECALL_SERVICE == 10

    def test_service_type_is_intenum(self):
        """Проверка типа ServiceType."""
        from egts.constants import ServiceType
        assert issubclass(ServiceType, IntEnum)


class TestResultCode:
    """Тесты для ResultCode (приложение В)."""

    def test_result_code_exists(self):
        """Проверка существования перечисления ResultCode."""
        from egts.constants import ResultCode
        assert ResultCode is not None

    def test_result_code_basic_values(self):
        """Проверка основных значений ResultCode."""
        from egts.constants import ResultCode
        assert ResultCode.EGTS_PC_OK == 0
        assert ResultCode.EGTS_PC_IN_PROGRESS == 1
        assert ResultCode.EGTS_PC_UNS_PROTOCOL == 128
        assert ResultCode.EGTS_PC_DECRYPT_ERROR == 129

    def test_result_code_is_intenum(self):
        """Проверка типа ResultCode."""
        from egts.constants import ResultCode
        assert issubclass(ResultCode, IntEnum)


class TestRecordFlags:
    """Тесты для RecordFlags (таблица 15)."""

    def test_record_flags_exists(self):
        """Проверка существования перечисления RecordFlags."""
        from egts.constants import RecordFlags
        assert RecordFlags is not None

    def test_record_flags_values(self):
        """Проверка значений RecordFlags."""
        from egts.constants import RecordFlags
        assert RecordFlags.SSODR == 0b00000001
        assert RecordFlags.SODR == 0b00000010
        assert RecordFlags.PPT == 0b00000100
        assert RecordFlags.MFE == 0b00001000
        assert RecordFlags.EVF == 0b00010000
        assert RecordFlags.EOBF == 0b00100000

    def test_record_flags_is_intflag(self):
        """Проверка типа RecordFlags."""
        from egts.constants import RecordFlags
        assert issubclass(RecordFlags, IntFlag)

    def test_record_flags_combination(self):
        """Проверка комбинации флагов."""
        from egts.constants import RecordFlags
        combined = RecordFlags.SSODR | RecordFlags.EVF
        assert combined == 0b00010001


class TestAuthSubrecordType:
    """Тесты для AuthSubrecordType (таблица 17)."""

    def test_auth_subrecord_type_exists(self):
        """Проверка существования перечисления AuthSubrecordType."""
        from egts.constants import AuthSubrecordType
        assert AuthSubrecordType is not None

    def test_auth_subrecord_type_values(self):
        """Проверка значений AuthSubrecordType."""
        from egts.constants import AuthSubrecordType
        assert AuthSubrecordType.EGTS_SR_RECORD_RESPONSE == 0
        assert AuthSubrecordType.EGTS_SR_TERM_IDENTITY == 1
        assert AuthSubrecordType.EGTS_SR_MODULE_DATA == 2
        assert AuthSubrecordType.EGTS_SR_VEHICLE_DATA == 3
        assert AuthSubrecordType.EGTS_SR_AUTH_PARAMS == 4
        assert AuthSubrecordType.EGTS_SR_AUTH_INFO == 5
        assert AuthSubrecordType.EGTS_SR_SERVICE_INFO == 6
        assert AuthSubrecordType.EGTS_SR_RESULT_CODE == 7

    def test_auth_subrecord_type_is_intenum(self):
        """Проверка типа AuthSubrecordType."""
        from egts.constants import AuthSubrecordType
        assert issubclass(AuthSubrecordType, IntEnum)


class TestCommandSubrecordType:
    """Тесты для CommandSubrecordType (таблица 28)."""

    def test_command_subrecord_type_exists(self):
        """Проверка существования перечисления CommandSubrecordType."""
        from egts.constants import CommandSubrecordType
        assert CommandSubrecordType is not None

    def test_command_subrecord_type_values(self):
        """Проверка значений CommandSubrecordType."""
        from egts.constants import CommandSubrecordType
        assert CommandSubrecordType.EGTS_SR_RECORD_RESPONSE == 0
        assert CommandSubrecordType.EGTS_SR_COMMAND_DATA == 51

    def test_command_subrecord_type_is_intenum(self):
        """Проверка типа CommandSubrecordType."""
        from egts.constants import CommandSubrecordType
        assert issubclass(CommandSubrecordType, IntEnum)


class TestCommandType:
    """Тесты для CommandType (таблица 29)."""

    def test_command_type_exists(self):
        """Проверка существования перечисления CommandType."""
        from egts.constants import CommandType
        assert CommandType is not None

    def test_command_type_values(self):
        """Проверка значений CommandType."""
        from egts.constants import CommandType
        assert CommandType.CT_COMCONF == 0b0001
        assert CommandType.CT_MSGCONF == 0b0010
        assert CommandType.CT_MSGFROM == 0b0011
        assert CommandType.CT_MSGTO == 0b0100
        assert CommandType.CT_COM == 0b0101
        assert CommandType.CT_DELCOM == 0b0110
        assert CommandType.CT_SUBREQ == 0b0111
        assert CommandType.CT_DELIV == 0b1000

    def test_command_type_is_intenum(self):
        """Проверка типа CommandType."""
        from egts.constants import CommandType
        assert issubclass(CommandType, IntEnum)


class TestCommandConfirmType:
    """Тесты для CommandConfirmType (таблица 29)."""

    def test_command_confirm_type_exists(self):
        """Проверка существования перечисления CommandConfirmType."""
        from egts.constants import CommandConfirmType
        assert CommandConfirmType is not None

    def test_command_confirm_type_values(self):
        """Проверка значений CommandConfirmType."""
        from egts.constants import CommandConfirmType
        assert CommandConfirmType.CC_OK == 0b0000
        assert CommandConfirmType.CC_ERROR == 0b0001
        assert CommandConfirmType.CC_ILL == 0b0010
        assert CommandConfirmType.CC_DEL == 0b0011
        assert CommandConfirmType.CC_NFOUND == 0b0100
        assert CommandConfirmType.CC_NCONF == 0b0101
        assert CommandConfirmType.CC_INPROG == 0b0110

    def test_command_confirm_type_is_intenum(self):
        """Проверка типа CommandConfirmType."""
        from egts.constants import CommandConfirmType
        assert issubclass(CommandConfirmType, IntEnum)


class TestCommandCode:
    """Тесты для CommandCode (таблица 32)."""

    def test_command_code_exists(self):
        """Проверка существования перечисления CommandCode."""
        from egts.constants import CommandCode
        assert CommandCode is not None

    def test_command_code_values(self):
        """Проверка значений CommandCode."""
        from egts.constants import CommandCode
        assert CommandCode.EGTS_RAW_DATA == 0x0000
        assert CommandCode.EGTS_TEST_MODE == 0x0001
        assert CommandCode.EGTS_CONFIG_RESET == 0x0006
        assert CommandCode.EGTS_SET_AUTH_CODE == 0x0007
        assert CommandCode.EGTS_RESTART == 0x0008

    def test_command_code_is_intenum(self):
        """Проверка типа CommandCode."""
        from egts.constants import CommandCode
        assert issubclass(CommandCode, IntEnum)


class TestParameterCode:
    """Тесты для ParameterCode (таблицы 34 и 47)."""

    def test_parameter_code_exists(self):
        """Проверка существования перечисления ParameterCode."""
        from egts.constants import ParameterCode
        assert ParameterCode is not None

    def test_parameter_code_radio_values(self):
        """Проверка значений параметров радио mute."""
        from egts.constants import ParameterCode
        assert ParameterCode.EGTS_RADIO_MUTE_DELAY == 0x0201
        assert ParameterCode.EGTS_RADIO_UNMUTE_DELAY == 0x0202

    def test_parameter_code_gprs_values(self):
        """Проверка значений параметров GPRS."""
        from egts.constants import ParameterCode
        assert ParameterCode.EGTS_GPRS_APN == 0x0203
        assert ParameterCode.EGTS_SERVER_ADDRESS == 0x0204
        assert ParameterCode.EGTS_SIM_PIN == 0x0205

    def test_parameter_code_ecall_values(self):
        """Проверка значений параметров eCall."""
        from egts.constants import ParameterCode
        assert ParameterCode.EGTS_ECALL_TEST_NUMBER == 0x0208
        assert ParameterCode.EGTS_ECALL_SIGNAL_INTERNAL == 0x020F
        assert ParameterCode.EGTS_ECALL_SIGNAL_EXTERNAL == 0x0210

    def test_parameter_code_vehicle_values(self):
        """Проверка значений параметров транспортного средства."""
        from egts.constants import ParameterCode
        assert ParameterCode.EGTS_VEHICLE_VIN == 0x0311
        assert ParameterCode.EGTS_VEHICLE_PROPULSION_STORAGE_TYPE == 0x0313

    def test_parameter_code_unit_values(self):
        """Проверка значений параметров устройства."""
        from egts.constants import ParameterCode
        assert ParameterCode.EGTS_UNIT_ID == 0x0404
        assert ParameterCode.EGTS_UNIT_IMEI == 0x0405

    def test_parameter_code_is_intenum(self):
        """Проверка типа ParameterCode."""
        from egts.constants import ParameterCode
        assert issubclass(ParameterCode, IntEnum)


class TestFirmwareSubrecordType:
    """Тесты для FirmwareSubrecordType (таблица 35)."""

    def test_firmware_subrecord_type_exists(self):
        """Проверка существования перечисления FirmwareSubrecordType."""
        from egts.constants import FirmwareSubrecordType
        assert FirmwareSubrecordType is not None

    def test_firmware_subrecord_type_values(self):
        """Проверка значений FirmwareSubrecordType."""
        from egts.constants import FirmwareSubrecordType
        assert FirmwareSubrecordType.EGTS_SR_RECORD_RESPONSE == 0
        assert FirmwareSubrecordType.EGTS_SR_SERVICE_PART_DATA == 33
        assert FirmwareSubrecordType.EGTS_SR_SERVICE_FULL_DATA == 34

    def test_firmware_subrecord_type_is_intenum(self):
        """Проверка типа FirmwareSubrecordType."""
        from egts.constants import FirmwareSubrecordType
        assert issubclass(FirmwareSubrecordType, IntEnum)


class TestEcallSubrecordType:
    """Тесты для EcallSubrecordType (таблица 40)."""

    def test_ecall_subrecord_type_exists(self):
        """Проверка существования перечисления EcallSubrecordType."""
        from egts.constants import EcallSubrecordType
        assert EcallSubrecordType is not None

    def test_ecall_subrecord_type_values(self):
        """Проверка значений EcallSubrecordType."""
        from egts.constants import EcallSubrecordType
        assert EcallSubrecordType.EGTS_SR_RECORD_RESPONSE == 0
        assert EcallSubrecordType.EGTS_SR_ACCEL_DATA == 20
        assert EcallSubrecordType.EGTS_SR_RAW_MSD_DATA == 40
        assert EcallSubrecordType.EGTS_SR_TRACK_DATA == 62

    def test_ecall_subrecord_type_is_intenum(self):
        """Проверка типа EcallSubrecordType."""
        from egts.constants import EcallSubrecordType
        assert issubclass(EcallSubrecordType, IntEnum)


class TestCharset:
    """Тесты для Charset (таблица 29)."""

    def test_charset_exists(self):
        """Проверка существования перечисления Charset."""
        from egts.constants import Charset
        assert Charset is not None

    def test_charset_values(self):
        """Проверка значений Charset."""
        from egts.constants import Charset
        assert Charset.CP1251 == 0
        assert Charset.ASCII == 1
        assert Charset.BINARY == 2
        assert Charset.LATIN1 == 3
        assert Charset.BINARY2 == 4
        assert Charset.JIS == 5
        assert Charset.CYRILLIC == 6
        assert Charset.LATIN_HEBREW == 7
        assert Charset.UCS2 == 8

    def test_charset_is_intenum(self):
        """Проверка типа Charset."""
        from egts.constants import Charset
        assert issubclass(Charset, IntEnum)


class TestServiceState:
    """Тесты для ServiceState (таблица 26)."""

    def test_service_state_exists(self):
        """Проверка существования перечисления ServiceState."""
        from egts.constants import ServiceState
        assert ServiceState is not None

    def test_service_state_values(self):
        """Проверка значений ServiceState."""
        from egts.constants import ServiceState
        assert ServiceState.EGTS_SST_IN_SERVICE == 0
        assert ServiceState.EGTS_SST_OUT_OF_SERVICE == 128
        assert ServiceState.EGTS_SST_DENIED == 129
        assert ServiceState.EGTS_SST_NO_CONF == 130
        assert ServiceState.EGTS_SST_TEMP_UNAVAIL == 131

    def test_service_state_is_intenum(self):
        """Проверка типа ServiceState."""
        from egts.constants import ServiceState
        assert issubclass(ServiceState, IntEnum)


class TestConstants:
    """Тесты для констант."""

    def test_prv_constant(self):
        """Проверка константы PRV."""
        from egts.constants import PRV
        assert PRV == 0x01

    def test_prf_constant(self):
        """Проверка константы PRF."""
        from egts.constants import PRF
        assert PRF == 0x00

    def test_tl_response_to_constant(self):
        """Проверка константы TL_RESPONSE_TO."""
        from egts.constants import TL_RESPONSE_TO
        assert TL_RESPONSE_TO == 5

    def test_tl_resent_attempts_constant(self):
        """Проверка константы TL_RESEND_ATTEMPTS."""
        from egts.constants import TL_RESEND_ATTEMPTS
        assert TL_RESEND_ATTEMPTS == 3

    def test_tl_reconnect_to_constant(self):
        """Проверка константы TL_RECONNECT_TO."""
        from egts.constants import TL_RECONNECT_TO
        assert TL_RECONNECT_TO == 30

    def test_egts_sl_not_auth_to_constant(self):
        """Проверка константы EGTS_SL_NOT_AUTH_TO."""
        from egts.constants import EGTS_SL_NOT_AUTH_TO
        assert EGTS_SL_NOT_AUTH_TO == 6

    def test_max_packet_size_constant(self):
        """Проверка константы MAX_PACKET_SIZE."""
        from egts.constants import MAX_PACKET_SIZE
        assert MAX_PACKET_SIZE == 65535

    def test_max_sfrd_size_constant(self):
        """Проверка константы MAX_SFRD_SIZE."""
        from egts.constants import MAX_SFRD_SIZE
        assert MAX_SFRD_SIZE == 65517

    def test_max_sms_packet_size_constant(self):
        """Проверка константы MAX_SMS_PACKET_SIZE."""
        from egts.constants import MAX_SMS_PACKET_SIZE
        assert MAX_SMS_PACKET_SIZE == 140

    def test_max_concat_sms_constant(self):
        """Проверка константы MAX_CONCAT_SMS."""
        from egts.constants import MAX_CONCAT_SMS
        assert MAX_CONCAT_SMS == 255

    def test_default_encoding_constant(self):
        """Проверка константы DEFAULT_ENCODING."""
        from egts.constants import DEFAULT_ENCODING
        assert DEFAULT_ENCODING == 'cp1251'

    def test_null_terminator_constant(self):
        """Проверка константы NULL_TERMINATOR."""
        from egts.constants import NULL_TERMINATOR
        assert NULL_TERMINATOR == b'\x00'
