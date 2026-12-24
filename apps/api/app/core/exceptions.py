class UnauthorizedError(Exception):
    def __init__(self, detail: str = "Unauthorized") -> None:
        self.detail = detail
        super().__init__(detail)


class ConflictError(Exception):
    def __init__(self, detail: str = "Conflict") -> None:
        self.detail = detail
        super().__init__(detail)


class VoiceProviderError(Exception):
    def __init__(self, detail: str = "Voice provider error") -> None:
        self.detail = detail
        super().__init__(detail)


class VoiceProviderConfigError(VoiceProviderError):
    def __init__(self, detail: str = "Voice provider is not configured") -> None:
        super().__init__(detail)


class VoiceProviderTimeoutError(VoiceProviderError):
    def __init__(self, detail: str = "Voice provider request timed out") -> None:
        super().__init__(detail)
