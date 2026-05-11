#usr/bin/env python3

import sys


class Dv:
    class sciRepresentation:
        def __init__(self,num :int,ptr :int,unit :str='1'):
            self.num : int = num
            self.ptr : int = ptr
            self.unit : str = unit
            self.prec : int = len(str(num))
            
    def __init__(self,value :float = 1.0,prec :int = 2,unit :str = "1"):
        self.value = value
        self.prec = prec
        self.unit = unit

        self.is_zero = False
        if value == 0:
            self.is_zero = True
    
    def from_sci(self, scinum:sciRepresentation):
        obj = Dv(
            value=scinum.num * (10 ** scinum.ptr),
            prec=scinum.prec,
            unit=scinum.unit
        )
        # self.value = scinum.num * (10 ** scinum.ptr)
        # self.prec = scinum.prec
        # self.unit = scinum.unit

        # self.is_zero = False
        # if self.value == 0:
        #     self.is_zero = True
        return obj
    
    def __str__(self):
        return f"{self.value:.{self.prec}f} {self.unit}"
    
    def getsci(self):
        

        strnum = str(self.value)
        numl = strnum.split(".")

        if len(numl) == 1:
            return Dv.sciRepresentation(0, 0, self.unit)
        
        intpart = numl[0]
        decpart = numl[1]

        num = intpart + decpart
        #  if the value is lower than 0
        if intpart == '0': 
            ptr = 0
            i = 0
            while i<len(decpart) and decpart[i] == '0':
                ptr -= 1
                i += 1
                
        # then the value is bigger than 0
        else:
            ptr = len(intpart) - 1

        return Dv.sciRepresentation(int(num), ptr, self.unit)


    def round2(self,target_prec :int = 2):
        if target_prec > self.prec:
            raise ValueError(f"too precise required target_prec:{target_prec} of {self.prec} ")
        
        elif target_prec == self.prec:
            return self
        
        elif target_prec <= 0:
            raise ValueError(f"invalid target precision (lower than 0): {target_prec}")
        
        elif self.is_zero:
            return Dv(0, target_prec, self.unit)
        
        scinum = self.getsci()
        sn = list(str(scinum.num))
        for i in range(scinum.prec - target_prec):
            numbit = sn[scinum.prec-1-i]
            numbiti = int(numbit)
            if numbiti < 5:
                sn = sn[:-1]
                scinum.prec -= 1
            
            elif numbiti > 5:
                sn = sn[:-1]
                scinum.prec -= 1
                sn[scinum.prec-1-i] = str(int(sn[scinum.prec-1-i]) + 1)
                
            elif numbiti == 5:
                if sn[scinum.prec-1-i-1]%2 == 0:
                    sn = sn[:-1]
                    sn[scinum.prec-1-i-1] = str(int(sn[scinum.prec-1-i-1]) + 1)
                    scinum.prec -= 1
        
        # update the scinum
        scinum.num = int("".join(sn))
        # debug:
        if scinum.prec != target_prec:
            print(f"scinum.prec: {scinum.prec} target_prec: {target_prec}")
            sys.exit(1)


        # convert back to normal representation
        if scinum.ptr >= 0: 
            intpart = str(scinum.num)[:scinum.ptr+1]
            decpart = str(scinum.num)[scinum.ptr+1:]
        
        else:
            intpart = '0'
            decpart = '0'*(-scinum.ptr-1) + str(scinum.num)
        value = float(intpart + "." + decpart)

        return Dv(value, target_prec, scinum.unit)
    
    def __add__(self, other):
        if self.unit != other.unit:
            raise ValueError(f"cannot add Dv with different units: {self.unit} and {other.unit}")
        
        return Dv(self.value + other.value, min(self.prec, other.prec), self.unit)
    
    def __sub__(self, other):
        if self.unit != other.unit:
            raise ValueError(f"cannot subtract Dv with different units: {self.unit} and {other.unit}")
        
        return Dv(self.value - other.value, min(self.prec, other.prec), self.unit)
    
    def __mul__(self, other):
        if self.unit == '1':
            return Dv(self.value * other.value, min(self.prec, other.prec), other.unit)
        
        elif other.unit == '1':
            return Dv(self.value * other.value, min(self.prec, other.prec), self.unit)
        
        elif self.unit == other.unit:
            return Dv(self.value * other.value, min(self.prec, other.prec), self.unit)
        
        else:
            raise ValueError(f"cannot multiply Dv with different units: {self.unit} and {other.unit}")
        
    def __truediv__(self, other):
        if other.value == 0:
            raise ValueError("cannot divide by zero")
        
        if self.unit == '1':
            return Dv(self.value / other.value, min(self.prec, other.prec), f"1/{other.unit}")
        
        elif other.unit == '1':
            return Dv(self.value / other.value, min(self.prec, other.prec), self.unit)
        
        elif self.unit == other.unit:
            return Dv(self.value / other.value, min(self.prec, other.prec), '1')
        
        else:
            raise ValueError(f"cannot divide Dv with different units: {self.unit} and {other.unit}")
        
    def __pow__(self, power):
        if self.unit != '1':
            raise ValueError(f"cannot power Dv with unit: {self.unit}")
        
        return Dv(self.value ** power, self.prec, '1')
    

    