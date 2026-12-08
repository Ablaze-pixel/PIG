from abc import ABC, abstractmethod

class VideoGameInterface(ABC):
    @abstractmethod
    def get_hours(self) -> int:
        pass
    @abstractmethod
    def set_hours(self, hours: int) -> None:
        pass
        
    @abstractmethod
    def get_storage_gb(self) -> int:
        pass
    @abstractmethod
    def set_storage_gb(self, storage: int) -> None:
        pass
        
    @abstractmethod
    def get_power_needed(self) -> int:
        pass
    @abstractmethod
    def set_power_needed(self, power: int) -> None:
        pass