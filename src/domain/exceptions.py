class DomainError(Exception):
    code: str
    message: str

    def __init__(self) -> None:
        super().__init__(self.message)

