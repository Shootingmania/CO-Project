import sys

register_decode = {
    "00000" : "x0", "00001" : "x1", "00001" : "x2", "00001" : "x3", "00001" : "x4", "00001" : "x5", "00001" : "x6", "00001" : "x7",
    "00001" : "x8", "00001" : "x9", "00001" : "x10", "00001" : "x11", "00001" : "x12", "00001" : "x13", "00001" : "x14", 
    "00001" : "x15", "00001" : "x16", "00001" : "x17", "00001" : "x18", "00001" : "x19", "00001" : "x20", "00001" : "x21",
    "00001" : "x22", "00001" : "x23", "00001" : "x24", "00001" : "x25", "00001" : "x26", "00001" : "x27", "00001" : "x28", 
    "00001" : "x29", "00001" : "x30", "00001" : "x31",
}

register_values = {
    "x0" : 0, "x1" : 0, "x2" : 0, "x3" : 0, "x4" : 0, "x5" : 0, "x6" : 0, "x7" : 0, "x8" : 0, "x9" : 0, "x10" : 0, "x11" : 0,
    "x12" : 0, "x13" : 0, "x14" : 0, "x15" : 0, "x16" : 0, "x17" : 0, "x18" : 0, "x19" : 0, "x20" : 0, "x21" : 0, "x22" : 0, 
    "x23" : 0, "x24" : 0, "x25" : 0, "x26" : 0, "x27" : 0, "x28" : 0, "x29" : 0, "x30" : 0, "x31" : 0,
}

register_names = {
    "x0" : "0x00010000", "x1" : "0x00010004", "x2" : "0x00010008", "x3" : "0x0001000C", "x4" : "0x00010010", "x5" : "0x00010014",
    "x6" : "0x00010018", "x7" : "0x0001001C", "x8" : "0x00010020", "x9" : "0x00010024", "x10" : "0x00010028", "x11" : "0x0001002C",
    "x12" : "0x00010030", "x13" : "0x00010034", "x14" : "0x00010038", "x15" : "0x0001003C", "x16" : "0x00010040", 
    "x17" : "0x00010044", "x18" : "0x00010048", "x19" : "0x0001004C", "x20" : "0x00010050", "x21" : "0x00010054", 
    "x22" : "0x00010058", "x23" : "0x0001005C", "x24" : "0x00010060", "x25" : "0x00010064", "x26" : "0x00010068", 
    "x27" : "0x0001006C", "x28" : "0x00010070", "x29" : "0x00010074", "x30" : "0x00010078", "x31" : "0x0001007C",
}

def convert_to_binary(number, bits):
    number = int(number)
    if number < 0:
        number = (1 << bits) + number
    return format(number, f'0{bits}b')

def decimal(number, sign): # Binary to Decimal. --x-- Sign will take u or s, u => unsigned. s => signed(2's complement)
    digits = list(number)
    digits = digits[::-1]
    answer = 0
    n = 0
    for i in digits:
        answer += (2 ** n) * int(i)
        n += 1
    if sign == 'u':
        return answer
    if digits[0] == '1': #2's complement.
        answer = - ((2 ** len(digits)) - answer)
    return answer

def type_identify(opcode):
    if opcode == "0110011":
        optype = 'r'
    elif opcode == "0100011":
        optype = 's'
    elif opcode == "1100011":
        optype = 'b'
    elif opcode == "1101111":
        optype = 'j'
    elif ((opcode == "0110111") or (opcode == "0010111")):
        optype = 'u'
    else:
        optype = 's'
    
    return optype

def r_execute(bin_line): #bin_line is the machine Code line.
    funct7 = bin_line[:7]
    funct3 = bin_line[17:20]
    rs2 = bin_line[7:12]
    rs1 = bin_line[12:17]
    rd = bin_line[20:25]
    if funct7 == "0110011": #This is enough to know that it is subtraction
        register_values[register_decode[rd]] = register_values[register_decode[rs1]] - register_values[register_decode[rs2]]
    else: #This is because R-Type has only 2 types of funct7.
        if funct3 == "000": #add
            register_values[register_decode[rd]] = register_values[register_decode[rs1]] + register_values[register_decode[rs2]]

        elif funct3 == "001": #sll
            a = register_values[register_decode[rs2]]
            a = abs(a % 32) # Only lower 5 bits required.
            answer = register_values[register_decode[rs1]] * (2 ** a)
            answer = answer % (2 ** 32)
            if answer >= (2 ** 31):
                answer = answer - (2 ** 32)
            register_values[register_decode[rd]] = answer 

        elif funct3 == "010": #slt
            if (register_values[register_decode[rs1]] < register_values[register_decode[rs2]]):
                register_values[register_decode[rd]] = 1

        elif funct3 == "011": #sltu
            if register_values[register_decode[rs1]] < 0:
                a = (2 ** 32) + register_values[register_decode[rs1]] # Make positive. Our values will be stored in 2's complement.
            else:
                a = register_values[register_decode[rs1]]

            if register_values[register_decode[rs2]] < 0:
                b = (2 ** 32) + register_values[register_decode[rs2]]
            else:
                b = register_values[register_decode[rs2]] 

            if a < b:
                register_values[register_decode[rd]] = 1   
        
        elif funct3 == "100": #xor
            register_values[register_decode[rd]] = register_values[register_decode[rs1]] ^ register_values[register_decode[rs2]]

        elif funct3 == "101": #srl
            a = register_values[register_decode[rs2]]
            a = abs(a % 32) # Only lower 5 bits required.
            b = register_values[register_decode[rs1]]
            if a != 0: # if a = 0 then it is useless to even do anything.
                if register_values[register_decode[rs1]] < 0:
                    b = (2 ** 32) + register_values[register_decode[rs1]] # make into unsigned format first.
                answer = b // (2 ** a)

            register_values[register_decode[rd]] = answer

        elif funct3 == "110": #or
            register_values[register_decode[rd]] = register_values[register_decode[rs1]] | register_values[register_decode[rs2]]

        elif funct3 == "111": #and
            register_values[register_decode[rd]] = register_values[register_decode[rs1]] & register_values[register_decode[rs2]]    

def main():
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    initial_lines = []
    final_out = []

    with open(input_file, "r") as f:
        initial_lines = f.readlines().strip()

    PC = 0
    for i in initial_lines:
        opcode = i[25:] #6, 5, 4, 3, 2, 1, 0 has opcode
        optype = type_identify(opcode)

        if optype == 'r':
            r_execute(i)
            PC += 4

    output = '0b' + convert_to_binary(PC) + ' ' + '0b' + convert_to_binary(register_values["x0"]) + ' ' + '0b' + convert_to_binary(register_values["x1"]) + ' ' + '0b' + convert_to_binary(register_values["x2"]) + ' ' + '0b' + convert_to_binary(register_values["x3"]) + ' ' + '0b' + convert_to_binary(register_values["x4"]) + ' ' + '0b' + convert_to_binary(register_values["x5"]) + ' ' + '0b' + convert_to_binary(register_values["x6"]) + ' ' + '0b' + convert_to_binary(register_values["x7"]) + ' ' + '0b' + convert_to_binary(register_values["x8"]) + ' ' + '0b' + convert_to_binary(register_values["x9"]) + ' ' + '0b' + convert_to_binary(register_values["x10"]) + ' ' + '0b' + convert_to_binary(register_values["x11"]) + ' ' + '0b' + convert_to_binary(register_values["x12"]) + ' ' + '0b' + convert_to_binary(register_values["x13"]) + ' ' + '0b' + convert_to_binary(register_values["x14"]) + ' ' + '0b' + convert_to_binary(register_values["x15"]) + ' ' + '0b' + convert_to_binary(register_values["x16"]) + ' ' + '0b' + convert_to_binary(register_values["x17"]) + ' ' + '0b' + convert_to_binary(register_values["x18"]) + ' ' + '0b' + convert_to_binary(register_values["x19"]) + ' ' + '0b' + convert_to_binary(register_values["x20"]) + ' ' + '0b' + convert_to_binary(register_values["x21"]) + ' ' + '0b' + convert_to_binary(register_values["x22"]) + ' ' + '0b' + convert_to_binary(register_values["x23"]) + ' ' + '0b' + convert_to_binary(register_values["x24"]) + ' ' + '0b' + convert_to_binary(register_values["x25"]) + ' ' + '0b' + convert_to_binary(register_values["x26"]) + ' ' + '0b' + convert_to_binary(register_values["x27"]) + ' ' + '0b' + convert_to_binary(register_values["x28"]) + ' ' + '0b' + convert_to_binary(register_values["x29"]) + ' ' + '0b' + convert_to_binary(register_values["x30"]) + ' ' + '0b' + convert_to_binary(register_values["x31"])
    final_out.append(output)
    # Append in final_out.
    with open(output_file, "w") as f:
        for line in final_out:
            f.write(line + "\n")

if __name__ == "__main__":
    main()