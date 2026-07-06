from enum import Enum


class Plataforma(str, Enum):
    INSTAGRAM = "instagram"
    TIKTOK = "tiktok"


class EstadoCampania(str, Enum):
    BORRADOR = "borrador"
    ACTIVA = "activa"
    CERRADA = "cerrada"


class Tier(str, Enum):
    VIP = "vip"
    MEGA = "mega"
    MACRO = "macro"
    MID = "mid"
    MICRO = "micro"
    NANO = "nano"
    SIN_TIER = "sin_tier"


class TipoInteraccion(str, Enum):
    LIKE = "like"
    COMENTARIO = "comentario"
    SHARE = "share"
    VIEW = "view"


class TipoAlerta(str, Enum):
    BAJO_DESEMPENO = "bajo_desempeno"
    ALTO_DESEMPENO = "alto_desempeno"
