from app.features.coupon.service import apply_coupon, status


def test_status():
    assert status() == {"feature": "coupon", "status": "ok"}


def test_cupom_desconhecido_devolve_mensagem_amigavel_e_nao_altera_total():
    resultado = apply_coupon("CUPOMFALSO", 100.0)

    assert resultado["valid"] is False
    assert resultado["discount"] == 0.0
    assert resultado["total"] == 100.0
    assert "Cupom não encontrado" in resultado["message"]



def test_cupom_valido_aplica_desconto_de_10_porcento():
    resultado = apply_coupon("BEMVINDO10", 100.0)

    assert resultado["valid"] is True
    assert resultado["discount"] == 10.0
    assert resultado["total"] == 90.0


def test_cupom_vazio_solicita_codigo():
    resultado = apply_coupon("", 100.0)

    assert resultado["valid"] is False
    assert resultado["discount"] == 0.0
    assert resultado["total"] == 100.0
    assert "Informe um código" in resultado["message"]
