
def status() -> dict[str, str]:
    return {"feature": "coupon", "status": "ok"}


def apply_coupon(code: str, total: float) -> dict:
    code = (code or "").strip().upper()

    if not code:
        return {
            "valid": False,
            "code": "",
            "discount": 0.0,
            "total": total,
            "message": "Informe um código de cupom.",
        }

    if code == "BEMVINDO10":
        discount = round(total * 0.10, 2)
        final_total = round(total - discount, 2)

        return {
            "valid": True,
            "code": code,
            "discount": discount,
            "total": final_total,
            "message": "Cupom aplicado! Você recebeu 10% de desconto.",
        }

    return {
        "valid": False,
        "code": code,
        "discount": 0.0,
        "total": total,
        "message": "Cupom não encontrado. Confira o código e tente novamente.",
    }
