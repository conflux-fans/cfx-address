import pytest
from cfx_address.address import (
    Base32Address,
    get_base32_address_factory,
)
from cfx_utils.exceptions import (
    InvalidNetworkId,
    InvalidAddress, 
    InvalidBase32Address,
    InvalidHexAddress, 
    InvalidConfluxHexAddress, 
)

hex_address = "0x1ECdE7223747601823f7535d7968Ba98b4881E09"
checksum_address = "0x1ECdE7223747601823f7535d7968Ba98b4881E09"

testnet_verbose_address = "CFXTEST:TYPE.USER:AATP533CG7D0AGBD87KZ48NJ1MPNKCA8BE1RZ695J4"
testnet_address = "cfxtest:aatp533cg7d0agbd87kz48nj1mpnkca8be1rz695j4"
shortened_testnet_address = "cfxtest:aat...95j4"

mainnet_address = "cfx:aatp533cg7d0agbd87kz48nj1mpnkca8be7ggp3vpu"
mainnet_verbose_address = "CFX:TYPE.USER:AATP533CG7D0AGBD87KZ48NJ1MPNKCA8BE7GGP3VPU"
shortened_mainnet_address = "cfx:aat...7ggp3vpu"
compressed_shortened_mainnet_address = "cfx:aat...3vpu"
custom_net_address = "net8888:aatp533cg7d0agbd87kz48nj1mpnkca8beh6tx5zc7"

invalid_hex_address= "0x252d251c36aec31072b90a85b95bf9435b07edb8"
invalid_type_address = "CFX:TYPE.NULL:AATP533CG7D0AGBD87KZ48NJ1MPNKCA8BE7GGP3VPU"
invalid_net_address = "ETH:TYPE.USER:AATP533CG7D0AGBD87KZ48NJ1MPNKCA8BE1RZ695J4"
mixed_testnet_address = "CFXTEST:aatp533cg7d0agbd87kz48nj1mpnkca8be1rz695j4"
invalids = [ "TYPE.USER:AATP533CG7D0AGBD87KZ48NJ1MPNKCA8BE1RZ695J4",
    "CFXTEST:TYPE.USER",
    "CFXTEST",
    "AATP533CG7D0AGBD87KZ48NJ1MPNKCA8BE1RZ695J4",
    "0x1ecde7223747601823f7535d7968ba98b4881e09",
]

# an unknown address type, should ignore
unknown_type_address = "CFX:GOD:AATP533CG7D0AGBD87KZ48NJ1MPNKCA8BE7GGP3VPU"

mapped_evm_space_address = "0x349f086998cF4a0C5a00b853a0E93239D81A97f6"

eoa_address = "0xd43d2a93e97245E290feE74276a1EF8D275bE646"
# converted_address = "0x143d2a93e97245e290fee74276a1ef8d275be646"

pk = "0xdacdaeba8e391e7649d3ac4b5329ca0e202d38facd928d88b5f729b89a497e43cc4ad3816fcfdb241497b3b43862afb4c899bc284bf60feca4ee66ff868d1feb"
pk_address = "0x152d251c36aec31072b90a85b95bf9435b07edb8"

def test_validation():
    assert Base32Address.is_valid_base32(testnet_address)
    assert Base32Address.is_valid_base32(mainnet_address)
    assert Base32Address.is_valid_base32(custom_net_address)
    assert Base32Address.is_valid_base32(testnet_verbose_address)
    assert Base32Address.is_valid_base32(testnet_verbose_address.lower())
    assert Base32Address.is_valid_base32(testnet_address.upper())
    assert not Base32Address.is_valid_base32(invalid_net_address)
    assert not Base32Address.is_valid_base32(invalid_type_address)
    assert not Base32Address.is_valid_base32(mixed_testnet_address)
    assert Base32Address.is_valid_base32(unknown_type_address)
    for invalid in invalids:
        assert not Base32Address.is_valid_base32(invalid)
    

def test_encode():
    assert str(Base32Address.encode_base32(hex_address, 1)) == testnet_address
    assert str(Base32Address.encode_base32(hex_address, 1, True)) == testnet_verbose_address
    assert str(Base32Address.encode_base32(hex_address, 1029)) == mainnet_address
    assert str(Base32Address.encode_base32(hex_address, 1029, True)) == mainnet_verbose_address
    assert str(Base32Address.encode_base32(hex_address, 8888)) == custom_net_address
    with pytest.raises(InvalidNetworkId):
        Base32Address.encode_base32(hex_address, 0)
    with pytest.raises(InvalidHexAddress):
        Base32Address.encode_base32(testnet_address, 1)
    with pytest.raises(InvalidAddress):
        Base32Address.encode_base32(invalid_net_address, 1)
    with pytest.raises(InvalidConfluxHexAddress):
        Base32Address.encode_base32(eoa_address, 1)

def test_equals_and_ne():
    assert Base32Address.equals(testnet_address, testnet_verbose_address)
    assert not Base32Address.equals(testnet_address, mainnet_address)
    assert not Base32Address(testnet_address) != testnet_verbose_address
    assert not testnet_verbose_address != Base32Address(testnet_address)
    assert not testnet_address != Base32Address(testnet_verbose_address)
    assert not Base32Address(testnet_verbose_address) != testnet_address
    assert Base32Address(testnet_address) != object()

def test_zero_address():
    assert str(Base32Address.zero_address(1)) == "cfxtest:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa6f0vrcsw"
    assert str(Base32Address.zero_address(1, True)) == "CFXTEST:TYPE.NULL:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA6F0VRCSW"

def test_util():
    assert Base32Address.calculate_mapped_evm_space_address(testnet_address) == mapped_evm_space_address
    assert Base32Address.shorten_base32_address(testnet_address) == shortened_testnet_address

def test_decode():
    assert Base32Address.decode(mainnet_address)["hex_address"] == hex_address
    assert Base32Address.decode(mainnet_address)["network_id"] == 1029
    assert Base32Address.decode(mainnet_address)["address_type"] == 'user'
    with pytest.raises(InvalidBase32Address):
        Base32Address.decode(invalid_type_address)
    for invalid in invalids:
        with pytest.raises(InvalidBase32Address):
            Base32Address.decode(invalid)

def test_instance():
    instance = Base32Address(testnet_address)
    assert instance.network_id == 1
    assert instance.hex_address == hex_address
    # assert instance.eth_checksum_address == checksum_address
    assert instance.verbose_address == testnet_verbose_address
    assert instance.address_type == "user"
    assert f"{instance}" == testnet_address
    assert instance.abbr == shortened_testnet_address
    assert instance.mapped_evm_space_address == mapped_evm_space_address
    
    assert Base32Address(mainnet_verbose_address, None, True).abbr == shortened_mainnet_address
    assert Base32Address(mainnet_verbose_address, None).compressed_abbr == compressed_shortened_mainnet_address
    
    # test __eq__
    assert instance == testnet_verbose_address
    assert instance == testnet_address


def test_init_from_trusted():
    instance = Base32Address(testnet_verbose_address, _from_trust=True)
    assert isinstance(instance, Base32Address)
    assert isinstance(instance.hex_address, str)
    assert instance.network_id == 1
    assert instance.hex_address == hex_address
    # assert instance.eth_checksum_address == checksum_address
    assert instance.verbose_address == testnet_verbose_address
    assert instance.address_type == "user"
    assert instance.abbr == shortened_testnet_address
    assert instance.mapped_evm_space_address == mapped_evm_space_address
    
    assert Base32Address(mainnet_verbose_address, None, True).abbr == shortened_mainnet_address
    assert Base32Address(mainnet_verbose_address, None).compressed_abbr == compressed_shortened_mainnet_address
    
    # test __eq__
    assert instance == testnet_verbose_address
    assert instance == testnet_address

def test_init_with_none_verbose():
    instance = Base32Address(testnet_verbose_address, verbose=None)
    assert str(instance) == str(testnet_verbose_address)
    
    instance = Base32Address(mainnet_verbose_address, network_id=1, verbose=None)
    assert str(instance) == str(testnet_verbose_address), "verbose should be preserved!"

def test_init_from_invalid_type():
    with pytest.raises(InvalidConfluxHexAddress):
        instance = Base32Address(invalid_hex_address, 1)
    with pytest.raises(InvalidConfluxHexAddress):
        Base32Address.encode_base32(invalid_hex_address, 1)
    Base32Address.encode_base32(invalid_hex_address, 1, _ignore_invalid_type=True)
    instance = Base32Address(invalid_hex_address, 1, True, _ignore_invalid_type=True)
    assert instance.address_type == "invalid"

def test_init_from_invalid_base32_address():
    instance = Base32Address(invalid_hex_address, 1, True, _ignore_invalid_type=True)
    assert instance.address_type == "invalid"
    with pytest.raises(ValueError):
        # Cannot init from an invalid base32 str
        Base32Address(str(instance))
    # can init from an instance of Base32Address as it must be validated or allowed by _ignore_invalid_type
    init_from_instance = Base32Address(instance)
    assert init_from_instance.address_type == "invalid"

def test_init_from_public_key():
    instance = Base32Address.from_public_key(pk, 1)
    assert instance == Base32Address(pk_address, 1)

def test_with_default_network_id():
    Base32Address.default_network_id = 1
    assert Base32Address.default_network_id == 1
    assert Base32Address(mainnet_address) == testnet_address
    assert Base32Address(hex_address) == testnet_address
    assert Base32Address(hex_address) == testnet_address
    assert Base32Address.zero_address() == "cfxtest:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa6f0vrcsw"
    assert Base32Address.encode_base32(hex_address) == testnet_address

def test_base32_address_factory():
    testnet_factory = get_base32_address_factory(1)
    mainnet_factory = get_base32_address_factory(1029)
    assert testnet_factory(hex_address) == testnet_address
    assert mainnet_factory(hex_address) == mainnet_address
    with pytest.raises(InvalidNetworkId):
        testnet_factory.default_network_id = "3123123" # type: ignore


def test_decode_rejects_non_zero_version_byte():
    from cfx_address import base32 as cfx_base32

    prefix, body = testnet_address.split(":")
    raw = cfx_base32.decode(body[:-8])
    hex20, orig_checksum = raw[1:21], body[-8:]

    # Non-zero version byte with unchanged checksum must fail (all 255 non-zero bytes)
    for v in range(1, 256):
        mutated_payload = cfx_base32.encode(bytes([v]) + hex20)
        assert not Base32Address.is_valid_base32(f"{prefix}:{mutated_payload}{orig_checksum}")

    # Non-zero version byte even with recomputed matching checksum must also fail
    bad_payload = cfx_base32.encode(b"\x01" + hex20)
    recomputed_chk = Base32Address._create_checksum(prefix, bad_payload)
    with pytest.raises(InvalidBase32Address):
        Base32Address.decode(f"{prefix}:{bad_payload}{recomputed_chk}")

    # Non-zero trailing padding bits in the 34th payload character must fail
    # Last char of valid payload is 'e' (index 4 -> 00100); flipping bit 0 -> index 5 ('f')
    padded_payload = body[:-9] + "f"
    padded_chk = Base32Address._create_checksum(prefix, padded_payload)
    with pytest.raises(InvalidBase32Address):
        Base32Address.decode(f"{prefix}:{padded_payload}{padded_chk}")


@pytest.mark.parametrize(
    "bad_prefix",
    ["net+5", "net 5", "net-1", "net05", "net5_0", "net0", "net", "net1", "net1029"],
)
def test_decode_rejects_malformed_net_prefix(bad_prefix):
    from cfx_address import base32 as cfx_base32

    payload = cfx_base32.encode(b"\x00" + bytes.fromhex(hex_address[2:]))
    chk = Base32Address._create_checksum(bad_prefix, payload)
    with pytest.raises(InvalidBase32Address):
        Base32Address.decode(f"{bad_prefix}:{payload}{chk}")

