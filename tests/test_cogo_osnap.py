from types import SimpleNamespace as NS

from ui import cogo_install as CI


def test_add_mode_for_every_collection_type():
    for start in (("a", "b"), frozenset({"a", "b"}), ["a", "b"], {"a", "b"}):
        st = NS(osnap_modes=start)
        CI._add_mode(st, "osnap_modes", st.osnap_modes)
        assert "node" in st.osnap_modes and {"a", "b"} <= set(st.osnap_modes) and type(st.osnap_modes) is type(start)
    st = NS(osnap_modes=("a",))
    CI._add_mode(st, "osnap_modes", st.osnap_modes)
    assert st.osnap_modes == ("a", "node")
