import re

si_units = {
    'm': ('meter', 'm', ()),
    'kg': ('kilogram', 'kg', ()),
    's': ('second', 's', ()),
    'A': ('ampere', 'A', ()),
    'K': ('kelvin', 'K', ()),
    'mol': ('mole', 'mol', ()),
    'cd': ('candela', 'cd', ()),

}

defined_units = {}

class Unit_intepretation:
    def __init__(self,si_rep:tuple[tuple[tuple[Unit,int]],tuple[tuple[Unit,int]]]):
        self.si_rep = si_rep
        self.numerator = {}
        for unit, power in si_rep[0]:
            self.numerator[unit.short_name] = power
        self.denominator = {}
        for unit, power in si_rep[1]:
            self.denominator[unit.short_name] = power
    
    def show(self,flaver :int=1) -> str:
        if len(self.numerator) == 0 and len(self.denominator) == 0:
            return "1"
        
        if len(self.numerator) == 0:
            n_str = '1'
        else:
            n_str = '*'.join([f"{k}^{v}" for k,v in self.numerator.items()])

        if len(self.denominator) == 0:
            d_str = ''
        else:
            if flaver == 1:
                d_str = ' / (' + '*'.join([f"{k}^{v}" for k,v in self.denominator.items()]) + ')'
            
            elif flaver == 2:
                d_str = '*'.join([f"{k}^{-v}" for k,v in self.denominator.items()])
            
            else:
                raise ValueError(f"Invalid show flaver: {flaver}, it should be 1 or 2.")

        return n_str + d_str
    
    def __str__(self) -> str:
        return self.show()



class Unit:
    class ParseError(ValueError):
        def __init__(self, rep:str):
            super().__init__(f"Invalid si_rep format: {rep}, can't parse it.It should be like 'unit1^power1*unit2^power2' or 'unit1^power1/unit2^power2' or '(unit1^power1*unit2^power2)/(unit3^power3*unit4^power4)'")

    def __init__(self, name:str, short_name:str, symbol:str, 
                si_rep:Unit_intepretation|tuple[tuple[tuple[Unit,int]],tuple[tuple[Unit,int]]]|str # rep: ((unit, power), ...) / ((unit, power), ...)
                ):
        self.name = name
        self.short_name = short_name
        self.symbol = symbol
        self.si_rep = si_rep

        # check if redefine the SI unit
        if self.short_name in si_units:
            raise ValueError(f"Unit {self.short_name} is already defined as SI unit,you shouldn't redefine it.")
        
        if isinstance(si_rep, str):
            self.si_rep = self.parse_si_rep(si_rep)
        
        elif isinstance(si_rep, tuple):
            self.si_rep = Unit_intepretation(si_rep)

        defined_units[self.short_name] = self


    def _parse_si_rep_si(self, rep:str):
            # parse the si_rep string(only containing SI units) to si_rep tuple format
            rep = rep.replace(" ", "") # dealeting spaces.
            # special case for "1", which means dimensionless unit,although parse_si_rep() whll cpoe with it.
            if rep == '1':
                return (
                    ((1,1),),
                    ((1,1),)
                )
            
            # check if without '/' useage, which means all units are in the numerator
            if "/" not in rep:
                tmp1 = rep
                tmp2 = '1'
            # the situation that with '/' useage, which means there are units in both numerator and denominator
            else:
                tmp = rep.split("/")
                if len(tmp) != 2:
                    raise Unit.ParseError(rep)
                tmp1 = tmp[0]
                tmp2 = tmp[1]

            # dealing with '(' and ')' if they exist
            if tmp1.startswith("(") and tmp1.endswith(")"):
                tmp1 = tmp1[1:-1]
                tmp1 = tmp1.replace('(', '').replace(')', '') # avoid unnecessary '(' and ')' in the unit string, for example "(m^2)*(m^3)" should be treated as "m^2*m^3"
                
            if tmp2.startswith("(") and tmp2.endswith(")"):
                tmp2 = tmp2[1:-1]
                tmp2 = tmp2.replace('(', '').replace(')', '') # same as above

            ptn1 = re.compile(r"([a-zA-Z]+\^[\-\d][\d]*|[a-zA-Z])") # split to unit^power or unit, for example "m^2", "s^-1" or "kg"
            ul1 = ptn1.findall(tmp1)
            ul2 = ptn1.findall(tmp2)

            if not ul1 and not ul2:
                raise Unit.ParseError(rep)
            
            ptn2 = re.compile(r"([a-zA-Z]+)\^(-?\d+)") # for split unit^power into unit and power, for example "m^2" will be split to "m" and "2", "s^-1" will be split to "s" and "-1", and "kg" will be split to "kg" and "1"
            unitl1 = {}
            unitl2 = {}
            
            for i in range(len(ul1)):
                match = ptn2.match(ul1[i])
                if match:
                    if match.group(2).startswith('-'): # deal with the case that power is negative, for example "s^-1", we can convert it to "1/s"
                        ul2.append(f"{match.group(1)}^{match.group(2)[1:]}")
                        continue # jump to next 

                    # merge the same unit with different power, for example "m^2*m^3" should be merged to "m^5"
                    if match.group(1) not in unitl1:
                        unitl1[match.group(1)] = int(match.group(2))
                    else:
                        unitl1[match.group(1)] += int(match.group(2))
                else:
                    raise Unit.ParseError(rep)
            for i in range(len(ul2)):
                match = ptn2.match(ul2[i])
                if match:
                    if match.group(2).startswith('-'): # deal with the case that power is negative, for example "s^-1", we can convert it to "1/s"
                        ul1.append(f"{match.group(1)}^{match.group(2)[1:]}")
                        continue # jump to next

                    # merge the same unit with different power, for example "m^2*m^3" should be merged to "m^5"
                    if match.group(1) not in unitl2:
                        unitl2[match.group(1)] = int(match.group(2))
                    else:
                        unitl2[match.group(1)] += int(match.group(2))
                else:
                    raise Unit.ParseError(rep)
            
            # check if there are non-SI units
            for k in unitl1:
                if k not in si_units:
                    raise ValueError(f"Invalid SI unit: {match.group(1)} in si_rep: {rep},it might be an internal error, please check if your format is valid,or report the issue.")

            # merge the same unit in numerator and denominator, for example "m^2/m^3" should be merged to "1/m"
            for k,v in unitl2.items():
                if k in unitl1:
                    if unitl1[k] > v:
                        unitl1[k] -= v
                        del unitl2[k]
                    
                    elif unitl1[k] < v:
                        unitl2[k] -= v
                        del unitl1[k]
                    
                    else:
                        del unitl1[k]
                        del unitl2[k]

            
            # now we get unitl1 and unitl2, which are list of (unit, power) in numerator and denominator respectively. We need to check if the units are valid SI units and convert them to the format of ((unit, power), ...)
            # # check simple "unit1^power1*unit2^power2" useage,which don't have "(", "/" and ")"
            # if "(" not in rep and "/" not in rep and ")" not in rep:
            #     tmp1 = rep
            #     tmp2 = '1'
            #     # ptn = re.compile(r"([a-zA-Z]+)\^(-?\d+)")
            #     # matches = ptn.findall(rep)

            #     # if matches:
            #     #     tmp1 = []
            #     #     for match in matches:
            #     #         unit_name = match[0]
            #     #         power = int(match[1])
            #     #         if unit_name not in si_unit:
            #     #             raise ValueError(f"Invalid SI unit: {unit_name} in si_rep: {rep}")
            #     #         tmp1.append((unit_name, power))
            #     #     return (tuple(tmp1), ((1,1),))
            #     # else:
            #     #     raise ValueError(f"Invalid si_rep format: {rep}, can't parse it.It should be like 'unit1^power1*unit2^power2' or '(unit1^power1*unit2^power2)/(unit3^power3*unit4^power4)'")

            # # check simple "(" useage
            # ptn = re.compile(r"\(([^)]+)\)/\(([^)]+)\)))")
            # match = ptn.match(rep)

            # if match:
            #     tmp1 = match.group(1)
            #     tmp2 = match.group(2)
            
            # else:
            #     raise ValueError(f"Invalid si_rep format: {rep}, can't parse it.It should be like '(unit1^power1*unit2^power2)/(unit3^power3*unit4^power4)'")
    def parse_si_rep(self, rep:str):
            ptn = re.compile(r"([a-zA-Z\_]+)\^?(-?\d+)?")
            all_units = ptn.findall(rep)
            if not all_units:
                if rep == '1':
                    return (
                        ((1,1),),
                        ((1,1),)
                    )
                else:
                    raise Unit.ParseError(rep)
            
            # pre-replace something like "m", which produce ("m","") in all_units, to ("m","1").
            for i in range(len(all_units)):
                if all_units[i][1] == '':
                    all_units[i] = (all_units[i][0], '1')
                
                elif all_units[i][1] == '0':
                    del all_units[i] # if the power is 0, we can ignore this unit, for example "m^0" is dimensionless and can be ignored.

            for unit_name, power in all_units:
                if unit_name not in si_units:
                    if unit_name in defined_units:
                        replaced_rep = str(defined_units[unit_name].si_rep)
                        rep = rep.replace(unit_name, replaced_rep)
                    else:
                        raise ValueError(f"Unknown unit: {unit_name} in si_rep: {rep}. Please check :\
                                         1.your format is valid,\
                                         2.you have defined the unit,\
                                         or report the issue.")
            # after replacing all non-SI units with their SI representation, we can parse the rep string again to get the final si_rep
            return self._parse_si_rep_si(rep)
