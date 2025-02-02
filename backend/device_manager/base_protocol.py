from abc import ABC, abstractmethod
from typing import Dict, Optional, Any


class CommProtocol(ABC):
    @abstractmethod
    async def connect(self, config: Dict[str, Any]) -> bool:
        pass

    @abstractmethod
    async def disconnect(self) -> None:
        pass

    @abstractmethod
    async def send_data(self, data: Any) -> bool:
        pass

    @abstractmethod
    async def recieve_data(self) -> Optional[Any]:
        pass