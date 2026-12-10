"""Testes para core.rtk_ntrip (Bloco VII - 2G-4 RTK tempo real)."""
import pytest
from unittest.mock import MagicMock, patch

from core import rtk_ntrip as NT


class TestNtripUrlParsing:
    """Testes de parsing de URL NTRIP."""

    def test_parse_ntrip_url_valida(self):
        """URL NTRIP valida deve ser parseada corretamente."""
        url = "ntrip://user:pass@host:2101/mountpoint"
        host, port, user, pwd, mount = NT.parse_ntrip_url(url)
        assert host == "host"
        assert port == 2101
        assert user == "user"
        assert pwd == "pass"
        assert mount == "mountpoint"

    def test_parse_ntrip_url_invalida(self):
        """URL NTRIP invalida deve levantar ValueError."""
        with pytest.raises(ValueError):
            NT.parse_ntrip_url("http://host:2101/mountpoint")
        with pytest.raises(ValueError):
            NT.parse_ntrip_url("ntrip://user@host:2101/mountpoint")
        with pytest.raises(ValueError):
            NT.parse_ntrip_url("ntrip://user:pass@host/mountpoint")


class TestNtripClient:
    """Testes do cliente NTRIP."""

    def test_instancia_ntrip_client(self):
        """Cliente NTRIP deve ser instanciavel."""
        client = NT.NtripClient(
            host="test.ntrip.org",
            port=2101,
            mountpoint="TEST",
            user="user",
            password="pass"
        )
        assert client.host == "test.ntrip.org"
        assert client.port == 2101
        assert client.mountpoint == "TEST"
        assert client.user == "user"
        assert client.password == "pass"

    def test_set_position(self):
        """Definicao de posicao para GGA."""
        client = NT.NtripClient("host", 2101, "MP", "u", "p")
        client.set_position(-23.55, -46.63, 760.0)
        assert client._position == (-23.55, -46.63, 760.0)


class TestRtcmParsing:
    """Testes de parsing RTCM3."""

    def test_parse_rtcm3_preambulo(self):
        """RTCM3 deve comecar com 0xD3."""
        # Mensagem RTCM3 valida (1005 - Stationary RTK Reference Station ARP)
        # Preamble 0xD3, length 0, msg_type 1005
        payload = bytes([0xD3, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00])
        # Testa se identifica preambulo
        assert NT.RTCM3_PREAMBLE == 0xD3

    def test_parse_rtcm3_buffer_vazio(self):
        """Buffer vazio nao deve gerar mensagens."""
        from core.rtk_ntrip import NtripClient
        client = NT.NtripClient("host", 2101, "MP", "u", "p")
        client._buffer = bytearray()
        msgs = list(client._parse_rtcm_buffer())
        assert msgs == []


class TestRtcmProcessor:
    """Testes do processador RTCM."""

    def test_msmtypes_contem_tipos_comuns(self):
        """RtcmProcessor deve conter tipos de mensagem comuns."""
        from core.rtk_ntrip import RtcmProcessor
        assert 1005 in NT.RtcmProcessor.MSMTYPES  # Stationary RTK Reference Station ARP
        assert 1006 in NT.RtcmProcessor.MSMTYPES  # Stationary RTK Reference Station ARP with Antenna Height
        assert 1007 in NT.RtcmProcessor.MSMTYPES  # Antenna Descriptor
        assert 1008 in NT.RtcmProcessor.MSMTYPES  # Antenna Descriptor & Serial Number
        assert 1033 in NT.RtcmProcessor.MSMTYPES  # Receiver and Antenna Descriptor


class TestRealTimeProcessor:
    """Testes do processador tempo real."""

    def test_setup_sem_bin_dir(self):
        """Setup deve falhar se bin_dir nao configurado."""
        from core.rtk_ntrip import RealTimeProcessor
        rt = RealTimeProcessor(MagicMock())
        rt.cfg = {}
        assert rt.setup({}) is False

    def test_setup_com_bin_dir(self):
        """Setup deve funcionar com bin_dir configurado."""
        from core.rtk_ntrip import RealTimeProcessor
        from core import rtk_tools as T
        rt = RealTimeProcessor(MagicMock())
        rt.cfg = {"bin_dir": "/fake/path"}
        with patch.object(T, "locate", return_value={"rnx2rtkp": "/fake/rnx2rtkp"}):
            assert rt.setup({}) is True


class TestRtkCommands:
    """Testes de integracao dos comandos RTK TEMPOREAL."""

    def test_comando_rtk_tempor_help(self):
        """Comando RTK TEMPOREAL sem args deve mostrar mensagem de subcomando desconhecido."""
        from core.rtk_ntrip import run_rtk_rt
        win = MagicMock()
        win.cli.log = MagicMock()
        win.commands = MagicMock()
        win.commands.start = MagicMock()
        win._rtk_realtime = None

        run_rtk_rt(win, "", [])
        win.cli.log.assert_called()
        # Verifica se logou a mensagem de subcomando desconhecido
        calls = [str(call) for call in win.cli.log.call_args_list]
        assert any("desconhecido" in str(call) for call in calls)

    def test_comando_invalido(self):
        """Subcomando invalido deve retornar erro."""
        from core.rtk_ntrip import run_rtk_rt
        win = MagicMock()
        win.cli.log = MagicMock()
        win.commands = MagicMock()
        win.commands.start = MagicMock()

        run_rtk_rt(win, "INVALIDO", [])
        calls = [str(call) for call in win.cli.log.call_args_list]
        assert any("desconhecido" in str(call) and "INVALIDO" in str(call) for call in calls)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])