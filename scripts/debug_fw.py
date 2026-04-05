from egts.services.firmware import ObjectDataHeader, ServicePartData
from egts.constants import ObjectType, ModuleType

odh = ObjectDataHeader(
    ot=ObjectType.OT_FIRMWARE,
    mt=ModuleType.MT_USV,
    ver=0x0100,
    wos=0x1234,
)
print(f'ODH size: {odh.size()}')
packed_odh = odh.pack()
print(f'ODH packed: {packed_odh.hex()} len={len(packed_odh)}')

# unpack
unpacked = ObjectDataHeader.unpack(packed_odh)
print(f'ODH unpacked size: {unpacked.size()}')

# ServicePartData
subrecord = ServicePartData(
    id=1, pn=1, epq=10, odh=odh, od=b'\x00\x01\x02\x03'
)
packed = subrecord.pack()
print(f'\nFull packed: {packed.hex()} len={len(packed)}')
print(f'  SRL={int.from_bytes(packed[2:4], "little")}')

unpacked2, new_off = ServicePartData.unpack(packed)
print(f'\nUnpacked:')
print(f'  id={unpacked2.id}, pn={unpacked2.pn}, epq={unpacked2.epq}')
print(f'  od={unpacked2.od}')
print(f'  odh.size()={unpacked2.odh.size() if unpacked2.odh else None}')
