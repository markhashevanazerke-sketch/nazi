class DomainError(Exception):
    """Бизнес-логика қабаттарының негізгі домендік қатесі."""


class BadRequestError(DomainError):
    """Жарамсыз бизнес-операция немесе сұраныс (HTTP 400)."""


class AuthError(DomainError):
    """Аутентификация сәтсіз немесе токен жарамсыз (HTTP 401)."""


class ForbiddenError(DomainError):
    """Қолжетімділік рұқсаты жоқ (HTTP 403)."""


class NotFoundError(DomainError):
    """Сұралған нысан табылмады (HTTP 404)."""


class ConflictError(DomainError):
    """Ресурс қақтығысы, мысалы бірегей өріс қайталанды (HTTP 409)."""


class ServiceUnavailableError(DomainError):
    """Сыртқы сервис (Keycloak) уақытша қолжетімсіз (HTTP 503)."""
