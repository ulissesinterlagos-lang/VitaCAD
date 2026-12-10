import aplicar_ajuste_janelas as A

CTX = "class X:\n    def a(self):\n"
SAMPLE = (CTX + "".join(old if i != 2 else old for i, (old, _n) in enumerate(A.PLAIN)).replace("\n\n", "\n")
          + "        # ---------------------------------------------------------- aba secoes\n        def _aba_secoes(self):\n            pass\n")


def test_transform_applies_every_anchor_once_and_is_idempotent():
    new, msg = A.transform(SAMPLE)
    assert msg == "ok" and "_ajustar_tamanho" in new and "def _scroll" in new and "return self._scroll(w)" in new and "QScrollArea" in new
    assert new.index("def _scroll") < new.index("def _aba_secoes")
    again, msg2 = A.transform(new)
    assert msg2 == "ja aplicado" and again == new


def test_missing_or_duplicated_anchor_changes_nothing():
    broken = SAMPLE.replace("self.resize(980, 720)", "self.resize(1, 1)")
    assert A.transform(broken)[0] is None
    dup = SAMPLE + A.PLAIN[1][0]
    assert A.transform(dup)[0] is None


def test_crlf_preserved_and_methods_indented_like_class_body():
    new, _ = A.transform(SAMPLE.replace("\n", "\r\n"))
    assert "\r\n" in new and "\n" not in new.replace("\r\n", "")
    assert "        def _ajustar_tamanho(self):" in new.replace("\r\n", "\n")
