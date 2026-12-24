"""Pure Python game-logic prototype; NOT Enfusion runtime code."""
from dataclasses import dataclass
TYPES=("LT","BALL","HE","AP","SUB")
@dataclass
class Interceptor:
    magazine_type:str|None=None
    magazine_rounds:int=0
    chambered:bool=False
    cocked:bool=False
    def attach(self,kind,rounds=7):
        if self.magazine_type is not None: raise ValueError("magazine already attached")
        if kind not in TYPES or not 0<=rounds<=7: raise ValueError("invalid magazine")
        self.magazine_type,self.magazine_rounds=kind,rounds
    def detach(self):
        if self.magazine_type is None: raise ValueError("no magazine")
        old=(self.magazine_type,self.magazine_rounds)
        self.magazine_type,self.magazine_rounds=None,0
        return old
    def cock_and_feed(self):
        if self.chambered: raise ValueError("chamber already loaded")
        if self.magazine_rounds<=0: raise ValueError("no bolt available")
        self.magazine_rounds-=1;self.chambered=True;self.cocked=True
    def fire(self):
        if not (self.chambered and self.cocked): raise ValueError("not ready")
        kind=self.magazine_type
        self.chambered=False;self.cocked=False
        return kind
