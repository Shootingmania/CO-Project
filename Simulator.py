import sys

register_decode = {
    "00000" : "x0", "00001" : "x1", "00010" : "x2", "00011" : "x3", "00100" : "x4", "00101" : "x5",
    "00110" : "x6", "00111" : "x7", "01000" : "x8", "01001" : "x9", "01010" : "x10", "01011" : "x11", 
    "01100" : "x12", "01101" : "x13", "01110" : "x14", "01111" : "x15", "10000" : "x16", "10001" : "x17", 
    "10010" : "x18", "10011" : "x19", "10100" : "x20", "10101" : "x21", "10110" : "x22", "10111" : "x23", 
    "11000" : "x24", "11001" : "x25", "11010" : "x26", "11011" : "x27", "11100" : "x28", "11101" : "x29", 
    "11110" : "x30", "11111" : "x31",
}

# We'll deal with the registers in decimal format. At the expense of uniformity, we aim for computational ease.
# Unsigned interpretation will require an extra bit of math. mod (2^32)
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

data_memory = { #Not stack
    i : '00000000' for i in range(65536, 65664) #0x0001_0000 to 0x0001_007F
}

stack_memory =  { # 0x0000_0100 to 0x0000_017F<-- THis is the last actual location. So initialisation is 380 not 383.
    i : '00000000' for i in range(256, 384)
}

#Helper function that will help re assemble Little Endian data from memory and read it.
def read(mem_loc_start, stackordata):
    if stackordata == 'data':
        returnval = data_memory[mem_loc_start + 3] + data_memory[mem_loc_start + 2] + data_memory[mem_loc_start + 1] + data_memory[mem_loc_start]
    elif stackordata == 'stack':
        returnval = stack_memory[mem_loc_start + 3] + stack_memory[mem_loc_start + 2] + stack_memory[mem_loc_start + 1] + stack_memory[mem_loc_start]
    return returnval

#Helper function to write data in Little Endian.
def write(mem_loc_start, data, stackordata):
    if stackordata == 'data':
        start = 24
        end = 32
        for i in range(mem_loc_start, mem_loc_start + 4):
            data_memory[i] = data[start:end]
            start -= 8
            end -= 8
    elif stackordata == 'stack':
        start = 24
        end = 32
        for i in range(mem_loc_start, mem_loc_start + 4):
            stack_memory[i] = data[start:end]
            start -= 8
            end -= 8

#This is a helper function that will REALLY HELP as I've now come to understand.
def normaliseto32(num, what): # Really dunno what to name the parameter so its just what.
    # what tells us whether we want it in unsigned or normally just check overflow, underflow and return.
    # It will be clear on reading ahead in the code.
    #  what will take u or n.
    num = num % (2 ** 32)
    if what == 'n':
        if num >= 2 ** 31:
            num -= 2 ** 32
        elif num < -(2 ** 31):
            num += 2 ** 32
    elif what == 'u':
        num = num % (2 ** 32) #Any number's unsigned interpretation is returned. A crazy but beautiful bit of maths really.

        #Example: 2 = 010. so -2 = 110. now in 3 bits. -2 % 8 = 6. DAMN! 6 is the unsigned interpretation of 110 in 3 bits. 
        # Just the same stuff for 32 bits. Because in 32 bits -2 is like 111111...110 so.. 
    return num


def reset(): # To keep x0 = 0, hardwired throughout.
    register_values["x0"] = 0

def convert_to_binary(number, bits):
    number = int(number)
    if number < 0:
        number = (1 << bits) + number
    return format(number, f'0{bits}b')

def decimal(number, sign): # Binary to Decimal. --x-- Sign will take u or s, u => unsigned. s => signed(2's complement)
    #NUMBER WILL BE RECEIVED IN STRING FORMAT!!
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
    elif opcode == "0000000":
        optype = 'a'
    else:
        optype = 'i'
    
    return optype

def r_execute(bin_line): #bin_line is the machine Code line.
    funct7 = bin_line[:7]
    funct3 = bin_line[17:20]
    rs2 = bin_line[7:12]
    rs1 = bin_line[12:17]
    rd = bin_line[20:25]
    if funct7 == "0100000": #This is enough to know that it is subtraction
        if funct3 == "000":
            register_values[register_decode[rd]] = register_values[register_decode[rs1]] - register_values[register_decode[rs2]]

        else: # mul bonus instruction.
            answer = (register_values[register_decode[rs1]] * register_values[register_decode[rs2]]) % (2 ** 32)
            register_values[register_decode[rd]] = answer

    else: #This is because R-Type has only 2 types of funct7.
        if funct3 == "000": #add
            register_values[register_decode[rd]] = register_values[register_decode[rs1]] + register_values[register_decode[rs2]]

        elif funct3 == "001": #sll
            a = register_values[register_decode[rs2]]
            a = a % 32 # Only lower 5 bits required, in the unsigned format so yeah. 
            answer = register_values[register_decode[rs1]] * (2 ** a)
            register_values[register_decode[rd]] = answer 

        elif funct3 == "010": #slt
            if (register_values[register_decode[rs1]] < register_values[register_decode[rs2]]):
                register_values[register_decode[rd]] = 1

        elif funct3 == "011": #sltu
            a = register_values[register_decode[rs1]] % (2 ** 32)
            b = register_values[register_decode[rs2]] % (2 ** 32)

            if a < b:
                register_values[register_decode[rd]] = 1   
        
        elif funct3 == "100": #xor
            register_values[register_decode[rd]] = register_values[register_decode[rs1]] ^ register_values[register_decode[rs2]]

        elif funct3 == "101": #srl
            a = register_values[register_decode[rs2]]
            a = a % 32 # Only lower 5 bits required.
            b = register_values[register_decode[rs1]] % (2 ** 32) # Unsigned interpretation.
            if a != 0: # if a = 0 then it is useless to even do anything.
                answer = b // (2 ** a)
            else:
                answer = register_values[register_decode[rs1]]

            register_values[register_decode[rd]] = answer

        elif funct3 == "110": #or
            register_values[register_decode[rd]] = register_values[register_decode[rs1]] | register_values[register_decode[rs2]]

        elif funct3 == "111": #and
            register_values[register_decode[rd]] = register_values[register_decode[rs1]] & register_values[register_decode[rs2]]

    # Crucial (or maybe not) observation is that only ONE of these if conditions will be executed always.
    # Also in each only rd is being abused. Hence,

    register_values[register_decode[rd]] = normaliseto32(register_values[register_decode[rd]], 'n')

    reset()     

def b_execute(bin_line, prog_counter):
    f3 = bin_line[17:20]
    #First descramble the immediate value.
    imm = bin_line[0] + bin_line[24] + bin_line[1:7] + bin_line[20:24] + '0' #12 bits received and 13th bit is 0.
    offset = decimal(imm, 's')

    #Now I need the registers, rs1 and rs2
    rs1 = bin_line[7:12]
    rs2 = bin_line[12:17]

    if f3 == "000": #beq
        if register_values[register_decode[rs1]] == register_values[register_decode[rs2]]:
            prog_counter += offset
        else:
            prog_counter += 4
    elif f3 == "001": #bne
        if register_values[register_decode[rs1]] != register_values[register_decode[rs2]]:
            prog_counter += offset
        else:
            prog_counter += 4
    elif f3 == "100": #blt
        if register_values[register_decode[rs1]] < register_values[register_decode[rs2]]:
            prog_counter += offset
        else:
            prog_counter += 4
    elif f3 == "101": #bge
        if register_values[register_decode[rs1]] >= register_values[register_decode[rs2]]:
            prog_counter += offset
        else:
            prog_counter += 4
    elif f3 == "110": #bltu
        unsignedrs1 = register_values[register_decode[rs1]] % (2 ** 32) # This is mathematically correct. It gives the unsigned interpretation upto 32 bits
        unsignedrs2 = register_values[register_decode[rs2]] % (2 ** 32)
        if unsignedrs1 < unsignedrs2:
            prog_counter += offset
        else:
            prog_counter += 4
    elif f3 == "111": #bgeu
        unsignedrs1 = register_values[register_decode[rs1]] % (2 ** 32) 
        unsignedrs2 = register_values[register_decode[rs2]] % (2 ** 32)
        if unsignedrs1 >= unsignedrs2:
            prog_counter += offset
        else:
            prog_counter += 4

    reset() #Precautionary even though not really necessary.
    return prog_counter  

def j_execute(bin_line, prog_counter):
    imm = 11 * bin_line[0] + bin_line[0] + bin_line[12:20] + bin_line[11] + bin_line[1:11] + '0' #32 bit offset, sign extended.
    rd = bin_line[20:25]
    offset = decimal(imm, 's')
    register_values[register_decode[rd]] = prog_counter + 4
    prog_counter += offset
    
    register_values[register_decode[rd]] = normaliseto32(register_values[register_decode[rd]], 'n')
    reset()
    return prog_counter

def u_execute(bin_line, prog_counter):
    opcode = bin_line[25:]
    imm = bin_line[0:20] + 12 * '0'
    num = decimal(imm, 's')
    rd = bin_line[20:25]
    if opcode == "0110111": #lui rd imm[31:12]
        register_values[register_decode[rd]] = num
    elif opcode == "0010111": #auipc rd imm[31:12]
        register_values[register_decode[rd]] = prog_counter + num
    
    register_values[register_decode[rd]] = normaliseto32(register_values[register_decode[rd]], 'n')
    
    reset()

# Only data memory writable right now. Stack to be worked on.
def s_execute(bin_line): #Little Endian followed.
    imm = 20 * bin_line[0] + bin_line[0:7] + bin_line[20:25]
    offset = decimal(imm, 's')
    rs2 = bin_line[7:12]
    rs1 = bin_line[12:17]
    mem_loc_start = register_values[register_decode[rs1]] + offset
    value_to_store = register_values[register_decode[rs2]]
    final_store = convert_to_binary(value_to_store, 32)
    try:
        write(mem_loc_start, final_store, 'data')
    except:
        raise MemoryError(f"FATAL! Memory Access Out of Bound!!") #This is for data_memory. Can't do the same for stack memory.

def i_execute(bin_line, prog_counter):
    opcode = bin_line[25:]
    funct3 = bin_line[17:20]
    rs1 = bin_line[12:17]
    rd = bin_line[20:25]
    imm = 20 * bin_line[0] + bin_line[0:12] #32 bit. Sign extended.
    offset = decimal(imm, 's')

    if opcode == "0000011":
        if funct3 == "010": #lw
            mem_loc_start = register_values[register_decode[rs1]] + offset

            read_value = read(mem_loc_start, 'data')
            read_value = decimal(read_value, 's')
            
            register_values[register_decode[rd]] = read_value
            prog_counter += 4
        elif funct3 == "000": #bonus rvrs
            value = register_values[register_decode[rs1]]
            binary = convert_to_binary(value, 32)
            binary = binary[::-1]
            store = decimal(binary, 's')
            register_values[register_decode[rd]] = store
            prog_counter += 4
            
    elif opcode == "0010011":
        if funct3 == "000": #addi
            register_values[register_decode[rd]] = register_values[register_decode[rs1]] + offset
            prog_counter += 4
        elif funct3 == "011": #sltiu
            a = register_values[register_decode[rs1]] % (2 ** 32) #Unsigned Math. Could've used the normalise function but this is better
            b = offset % (2 ** 32)
            if a < b:
                register_values[register_decode[rd]] = 1
            else:
                register_values[register_decode[rd]] = 0
        prog_counter += 4

    elif opcode == "1100111": #jalr
        register_values[register_decode[rd]] = prog_counter + 4
        prog_counter = register_values[register_decode[rs1]] + offset
        prog_counter = prog_counter & ~1 #Force LSB to 0. ~1 makes 000001 to 111110 and then the bitwise and will make LSB = 0
            
    register_values[register_decode[rd]] = normaliseto32(register_values[register_decode[rd]], 'n')
    reset() #Precautionary and needed.

    return prog_counter
    
#By design, this function cannot be triggered if halt command is encountered.
#Thus this must've been triggered by rst. Thus this is more like a rst function. But for sake of uniformity it has been named so.
def a_execute(): 
    for i in register_values.keys():
        register_values[i] = 0

    reset() #Again precautionary.

# Processor should halt for these conditions.
def stop(bin_line):
    if bin_line == "00000000000000000000000001100011": #beq zero,zero,0. Hardcoded :)
        return True
    elif (bin_line[25:] == "0000000") and (bin_line[17:20] == "000"): #halt command.
        return True
    
    return False

def main():
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    initial_lines = []
    final_out = []

    with open(input_file, "r") as f:
        initial_lines = [line.strip() for line in f.readlines()]

    halt = False
    PC = 0
    while halt == False:
        idx = PC // 4
        try:
            i = initial_lines[idx]
        except:
            break
            
        opcode = i[25:] #6, 5, 4, 3, 2, 1, 0 has opcode
        optype = type_identify(opcode)
        halt = stop(i)

        if halt:
            output = '0b' + convert_to_binary(PC, 32) + ' ' + '0b' + convert_to_binary(register_values["x0"], 32) + ' ' + '0b' + convert_to_binary(register_values["x1"], 32) + ' ' + '0b' + convert_to_binary(register_values["x2"], 32) + ' ' + '0b' + convert_to_binary(register_values["x3"], 32) + ' ' + '0b' + convert_to_binary(register_values["x4"], 32) + ' ' + '0b' + convert_to_binary(register_values["x5"], 32) + ' ' + '0b' + convert_to_binary(register_values["x6"], 32) + ' ' + '0b' + convert_to_binary(register_values["x7"], 32) + ' ' + '0b' + convert_to_binary(register_values["x8"], 32) + ' ' + '0b' + convert_to_binary(register_values["x9"], 32) + ' ' + '0b' + convert_to_binary(register_values["x10"], 32) + ' ' + '0b' + convert_to_binary(register_values["x11"], 32) + ' ' + '0b' + convert_to_binary(register_values["x12"], 32) + ' ' + '0b' + convert_to_binary(register_values["x13"], 32) + ' ' + '0b' + convert_to_binary(register_values["x14"], 32) + ' ' + '0b' + convert_to_binary(register_values["x15"], 32) + ' ' + '0b' + convert_to_binary(register_values["x16"], 32) + ' ' + '0b' + convert_to_binary(register_values["x17"], 32) + ' ' + '0b' + convert_to_binary(register_values["x18"], 32) + ' ' + '0b' + convert_to_binary(register_values["x19"], 32) + ' ' + '0b' + convert_to_binary(register_values["x20"], 32) + ' ' + '0b' + convert_to_binary(register_values["x21"], 32) + ' ' + '0b' + convert_to_binary(register_values["x22"], 32) + ' ' + '0b' + convert_to_binary(register_values["x23"], 32) + ' ' + '0b' + convert_to_binary(register_values["x24"], 32) + ' ' + '0b' + convert_to_binary(register_values["x25"], 32) + ' ' + '0b' + convert_to_binary(register_values["x26"], 32) + ' ' + '0b' + convert_to_binary(register_values["x27"], 32) + ' ' + '0b' + convert_to_binary(register_values["x28"], 32) + ' ' + '0b' + convert_to_binary(register_values["x29"], 32) + ' ' + '0b' + convert_to_binary(register_values["x30"], 32) + ' ' + '0b' + convert_to_binary(register_values["x31"], 32)
            final_out.append(output)
            continue

        if optype == 'r':
            r_execute(i)
            PC += 4
        elif optype == 'b':
            PC = b_execute(i, PC)
        elif optype == 'j':
            PC = j_execute(i, PC)
        elif optype == 'a':
            a_execute()
            PC += 4
        elif optype == 'u':
            u_execute(i, PC)
            PC += 4
        elif optype == 's':
            s_execute(i)
            PC += 4
        elif optype == 'i':
            PC = i_execute(i, PC)


        output = '0b' + convert_to_binary(PC, 32) + ' ' + '0b' + convert_to_binary(register_values["x0"], 32) + ' ' + '0b' + convert_to_binary(register_values["x1"], 32) + ' ' + '0b' + convert_to_binary(register_values["x2"], 32) + ' ' + '0b' + convert_to_binary(register_values["x3"], 32) + ' ' + '0b' + convert_to_binary(register_values["x4"], 32) + ' ' + '0b' + convert_to_binary(register_values["x5"], 32) + ' ' + '0b' + convert_to_binary(register_values["x6"], 32) + ' ' + '0b' + convert_to_binary(register_values["x7"], 32) + ' ' + '0b' + convert_to_binary(register_values["x8"], 32) + ' ' + '0b' + convert_to_binary(register_values["x9"], 32) + ' ' + '0b' + convert_to_binary(register_values["x10"], 32) + ' ' + '0b' + convert_to_binary(register_values["x11"], 32) + ' ' + '0b' + convert_to_binary(register_values["x12"], 32) + ' ' + '0b' + convert_to_binary(register_values["x13"], 32) + ' ' + '0b' + convert_to_binary(register_values["x14"], 32) + ' ' + '0b' + convert_to_binary(register_values["x15"], 32) + ' ' + '0b' + convert_to_binary(register_values["x16"], 32) + ' ' + '0b' + convert_to_binary(register_values["x17"], 32) + ' ' + '0b' + convert_to_binary(register_values["x18"], 32) + ' ' + '0b' + convert_to_binary(register_values["x19"], 32) + ' ' + '0b' + convert_to_binary(register_values["x20"], 32) + ' ' + '0b' + convert_to_binary(register_values["x21"], 32) + ' ' + '0b' + convert_to_binary(register_values["x22"], 32) + ' ' + '0b' + convert_to_binary(register_values["x23"], 32) + ' ' + '0b' + convert_to_binary(register_values["x24"], 32) + ' ' + '0b' + convert_to_binary(register_values["x25"], 32) + ' ' + '0b' + convert_to_binary(register_values["x26"], 32) + ' ' + '0b' + convert_to_binary(register_values["x27"], 32) + ' ' + '0b' + convert_to_binary(register_values["x28"], 32) + ' ' + '0b' + convert_to_binary(register_values["x29"], 32) + ' ' + '0b' + convert_to_binary(register_values["x30"], 32) + ' ' + '0b' + convert_to_binary(register_values["x31"], 32)
        final_out.append(output) # Append in final_out.

        
    with open(output_file, "w") as f:
        for line in final_out:
            f.write(line + "\n")

        for i in register_values.keys():
            f.write(register_names[i] + ": " + convert_to_binary(register_values[i], 32) + "\n")

if __name__ == "__main__":
    main()
