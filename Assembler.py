import sys

# mapping for the register ABI name to the actual number
REGISTER_FILE = {
    "zero": "00000", "ra": "00001", "sp": "00010", "gp": "00011",
    "tp": "00100", "t0": "00101", "t1": "00110", "t2": "00111",
    "s0": "01000", "fp": "01000", "s1": "01001", "a0": "01010",
    "a1": "01011", "a2": "01100", "a3": "01101", "a4": "01110",
    "a5": "01111", "a6": "10000", "a7": "10001", "s2": "10010",
    "s3": "10011", "s4": "10100", "s5": "10101", "s6": "10110",
    "s7": "10111", "s8": "11000", "s9": "11001", "s10": "11010",
    "s11": "11011", "t3": "11100", "t4": "11101", "t5": "11110",
    "t6": "11111",

    "x0": "00000",
    "x1": "00001",
    "x2": "00010",
    "x3": "00011",
    "x4": "00100",
    "x5": "00101",
    "x6": "00110",
    "x7": "00111",
    "x8": "01000",
    "x9": "01001",
    "x10": "01010",
    "x11": "01011",
    "x12": "01100",
    "x13": "01101",
    "x14": "01110",
    "x15": "01111",
    "x16": "10000",
    "x17": "10001",
    "x18": "10010",
    "x19": "10011",
    "x20": "10100",
    "x21": "10101",
    "x22": "10110",
    "x23": "10111",
    "x24": "11000",
    "x25": "11001",
    "x26": "11010",
    "x27": "11011",
    "x28": "11100",
    "x29": "11101",
    "x30": "11110",
    "x31": "11111",
}

OPERATIONS = {
    # R-type
    # FOR EACH OPERATION WE NEED THE FUNCT3 FUNCT7 AND THE OPCODE HAVE TO FILL THIS TABLE IN
    #rst and halt have been assigned a new type A-Type opcode = 0000000
    #mul was easily pushed into R-Type infrastructure. With a bit of effort, rvrs integrated with I-Type.
    "halt" : { 
        "type": "a",
        "opcode": "0000000",
        "funct3": "000",
    },
    "rst" : {
        "type": "a",
        "opcode": "0000000",
        "funct3": "001",
    },
    "mul": {
        "type": "r",
        "opcode": "0110011",
        "funct3": "001",
        "funct7": "0100000"
    },
    "rvrs": {
        "type": "i",
        "opcode": "0000011",
        "funct3": "000",
    },
    "add": {
        "type": "r",
        "opcode": "0110011",
        "funct3": "000",
        "funct7": "0000000"
    },
    "sub": {
        "type": "r",
        "opcode": "0110011",
        "funct3": "000",
        "funct7": "0100000"
    },
    "sll": {
        "type": "r",
        "opcode": "0110011",
        "funct3": "001",
        "funct7": "0000000"
    },
    "slt": {
        "type": "r",
        "opcode": "0110011",
        "funct3": "010",
        "funct7": "0000000"
    },
    "sltu": {
        "type": "r",
        "opcode": "0110011",
        "funct3": "011",
        "funct7": "0000000"
    },
    "xor": {
        "type": "r",
        "opcode": "0110011",
        "funct3": "100",
        "funct7": "0000000"
    },
    "srl": {
        "type": "r",
        "opcode": "0110011",
        "funct3": "101",
        "funct7": "0000000"
    },
    "or": {
        "type": "r",
        "opcode": "0110011",
        "funct3": "110",
        "funct7": "0000000"
    },
    "and":{
        "type": "r",
        "opcode": "0110011",
        "funct3": "111",
        "funct7": "0000000"
    },
    "lw": {
        "type": "i",
        "opcode": "0000011",
        "funct3": "010",
    },
    "addi": {
        "type": "i",
        "opcode": "0010011",
        "funct3": "000",
    },
    "sltiu": {
        "type": "i",
        "opcode": "0010011",
        "funct3": "011",
    },
    "jalr": {
        "type": "i",
        "opcode": "1100111",
        "funct3": "000",
    },
    "sw": {
        "type": "s",
        "opcode": "0100011",
        "funct3": "010",
    },
    "beq": {
        "type": "b",
        "opcode": "1100011",
        "funct3": "000",
    },
    "bne": {
        "type": "b",
        "opcode": "1100011",
        "funct3": "001",
    },
    "blt": {
        "type": "b",
        "opcode": "1100011",
        "funct3": "100",
    },
    "bge": {
        "type": "b",
        "opcode": "1100011",
        "funct3": "101",
    },
    "bltu": {
        "type": "b",
        "opcode": "1100011",
        "funct3": "110",
    },
    "bgeu": {
        "type": "b",
        "opcode": "1100011",
        "funct3": "111",
    },
    "lui": {
        "type": "u",
        "opcode": "0110111",
    },
    "auipc": {
        "type": "u",
        "opcode": "0010111",
    },
    "jal": {
        "type": "j",
        "opcode": "1101111",
    }
}

hexa = {
    "0" : 0,
    "1" : 1,
    "2" : 2,
    "3" : 3,
    "4" : 4,
    "5" : 5,
    "6" : 6,
    "7" : 7,
    "8" : 8,
    "9" : 9,
    "A" : 10,
    "B" : 11, 
    "C" : 12,
    "D" : 13,
    "E" : 14,
    "F" : 15,
}

line_number_track = {} # Dictionary to keep track of all the line numbers of processable lines.

def imm_process(x, line):
    answer = 0
    x = str(x)
    y = x.upper()
    if "X" in y:
        negative = False
        if y[0] == '-':
            negative = True
            y = y[1:]
        if y[:2] != "0X":
            raise ValueError(f"Invalid Hexadecimal Format! Line Number: {line_number_track[line]}")
        digits = y.split('X')[-1]
        if len(digits == 0):
            raise ValueError(f"Invalid Hexadecimal Format! Line number: {line_number_track[line]}")
        lst = []
        try:
            for i in digits:
                lst.append(hexa[i])
        except:
            raise KeyError(f"Invalid Hexadecimal Format! {line_number_track[line]}")
        
        lst2 = lst[::-1]
        for i in range(0, len(lst2)):
            answer = answer + ((16 ** i) * (lst2[i]))
        if (lst[0] >= 8):
            answer = -((2 ** (4 * len(lst))) - answer)
        if negative:
            answer = -answer
        return answer
    else:
        return int(x)

def convert_to_binary(number, bits):
    number = int(number)
    if number < 0:
        number = (1 << bits) + number
    return format(number, f'0{bits}b')
# [31:25] [24:20] [19:15] [14:12] [11:7] [6:0] distribution of every code

def r_type_binary(operation_name, rd, rs1, rs2):
    # FORMAT IS FUNCT 7 + RS2 + RS1 + FUNCT3 + RD + OPCODE
    return (OPERATIONS[operation_name]["funct7"] + REGISTER_FILE[rs2] + REGISTER_FILE[rs1] + OPERATIONS[operation_name][
        "funct3"]
            + REGISTER_FILE[rd] + OPERATIONS[operation_name]["opcode"])

def i_type_binary(operation_name, IMM, rs1, rd):
    IMM = convert_to_binary(IMM, 12)
    return (IMM + REGISTER_FILE[rs1] + OPERATIONS[operation_name]["funct3"]
            + REGISTER_FILE[rd] + OPERATIONS[operation_name]["opcode"])

def s_type_binary(operation_name , IMM , rs1 , rs2):
    IMM = convert_to_binary(IMM, 12)
    return (IMM[0:7] + REGISTER_FILE[rs2] + REGISTER_FILE[rs1] + OPERATIONS[operation_name]["funct3"] + IMM[7:12]
            + OPERATIONS[operation_name]["opcode"])

# Immediate scrambling is intrinsic to RISC-V.
def b_type_binary(operation_name , IMM, rs1, rs2):
    IMM = int(IMM)
    IMM = (IMM >> 1)
    IMM = convert_to_binary(IMM, 12)
    return (IMM[0] + IMM[2:8] + REGISTER_FILE[rs2] + REGISTER_FILE[rs1] + OPERATIONS[operation_name]["funct3"] + IMM[8:] + IMM[1] + OPERATIONS[operation_name]["opcode"])

def u_type_binary(operation_name , IMM , rd):
    IMM = int(IMM)
    IMM = convert_to_binary(IMM, 20)
    return (IMM[:] + REGISTER_FILE[rd] + OPERATIONS[operation_name]["opcode"])

def j_type_binary(operation_name , IMM , rd):
    IMM = int(IMM)
    IMM = IMM >> 1
    IMM = convert_to_binary(IMM, 20)
    return (IMM[0] + IMM[10:] + IMM[9] + IMM[1:9] + REGISTER_FILE[rd] + OPERATIONS[operation_name]["opcode"])

def a_type_binary(operation_name):
    return ('0' * 17 + OPERATIONS[operation_name]["funct3"] + '0' * 5 + OPERATIONS[operation_name]["opcode"])

def main():
    input_file = sys.argv[1]
    output_file = sys.argv[2]

    with open(input_file, "r") as f:
        initial_lines = f.readlines()

    labels = {} # Has the PC of each label.
    PC = 0
    # remove all the other nonsense from the initial lines and clean it up removing blanks also
    line_number = 0
    # line_number_track = {} # Dictionary to keep track of all the line numbers of processable lines.
    new_lines = []
    for line in initial_lines:
        line_number += 1
        line = line.strip().split("#")[0].strip()  # to remove assembly-level comments

        if not line:
            continue

        if ":" in line:
            # then this line must be a label
            parts = line.split(":")
            label = parts[0].strip()
            if " " in label:
                raise ValueError("Invalid Label Syntax!! ")
            
            if label in labels:
                raise KeyError(f"Duplicate label!!")
            
            labels[label] = PC

            if len(parts) > 1 and parts[1].strip():
                new_lines.append(parts[1].strip())
                PC += 4
                line_number_track[parts[1].strip()] = line_number
        
        else:
            new_lines.append(line)
            line_number_track[line] = line_number
            PC += 4

    # new_lines contains only the useful lines. PC Logic intact.
    # translate the assembly code to binary logic

    # each line has 2

    final_out = []
    curr_PC = 0 #Needed for b-type
    for line in new_lines: # This line variable is the same as the key to line number
        get_line = line.replace(",", " ").split()
        instruction_name = get_line[0]
        arguments = get_line[1:]

        # we can get the OP_TYPE TO FIND OUT THE NUMBER OF ARGUMENTS PASSED

        try:
            try:
                op_type = OPERATIONS[instruction_name]["type"]
            except:
                raise KeyError(f"Error in opcode name! Line number: {line_number_track[line]}")

            if op_type == "r":
                if (len(arguments) != 3):
                    raise ValueError(f"Invalid number of operands! Line number: {line_number_track[line]}")
                    
                rsd = arguments[0]
                rs1 = arguments[1]
                rs2 = arguments[2]
                if rsd not in REGISTER_FILE or rs1 not in REGISTER_FILE or rs2 not in REGISTER_FILE:
                    raise ValueError(f"Register encoding does not exist. Line number: {line_number_track[line]}")
                else:
                    output = r_type_binary(instruction_name, rsd, rs1, rs2)

            elif op_type == "i":
                # if the instruction is lw we have to do something differently    
                if instruction_name == "lw":
                    if (len(arguments) != 2):
                        raise ValueError(f"Invalid number of operands! Line number: {line_number_track[line]}")
                    rd = arguments[0]

                    # Parse offset(rs1)
                    try:
                        second_part = arguments[1]
                        imm_value, base_reg = second_part.split('(')
                        rs1 = base_reg.strip(')')
                        # imm = int(imm_value)
                    except:
                        raise ValueError(f"Invalid instruction format! Line Number: {line_number_track[line]}")
                    
                    try:
                        imm = imm_process(imm_value, line)
                    except:
                        raise ValueError(f"Invalid Immediate format {line_number_track[line]}")

                    if rd not in REGISTER_FILE or rs1 not in REGISTER_FILE:
                        raise ValueError(f"Register encoding does not exist. Line number: {line_number_track[line]}")

                    # imm = int(imm_value)

                    if ((imm < -(2**11)) or (imm > (2**11 - 1))): #12 bit number 2's complement
                        raise ValueError(f"Immediate out of range!! Line number: {line_number_track[line]}")

                    # Use I-type binary generation
                    output = i_type_binary(instruction_name, imm, rs1, rd)
                
                elif instruction_name == "rvrs":
                    if (len(arguments) != 2):
                        raise ValueError(f"Invalid number of operands! Line number: {line_number_track[line]}")
                    rd = arguments[0]
                    rs1 = arguments[1]

                    if rd not in REGISTER_FILE or rs1 not in REGISTER_FILE:
                        raise ValueError(f"Register encoding does not exist. Line number: {line_number_track[line]}")
                    
                    imm = 0 #Hardcoded this as rvrs doesn't require immediate value. Processor will effectively ignore this.

                    output = i_type_binary(instruction_name, imm, rs1, rd)

                else:
                    if (len(arguments) != 3):
                        raise ValueError(f"Invalid Number of Operands! Line number: {line_number_track[line]}")
                    # imm = int(arguments[2])
                    try:
                        imm = imm_process(arguments[2], line)
                    except:
                        raise ValueError(f"Invalid Immediate Format! {line_number_track[line]}")
                    
                    rd = arguments[0]
                    rs = arguments[1]
                    if rd not in REGISTER_FILE or rs not in REGISTER_FILE:
                        raise ValueError(f"Register encoding does not exist. Line number: {line_number_track[line]}")
                    
                    if ((imm < -(2**11)) or (imm > (2**11 - 1))): #12 bit number 2's complement
                        raise ValueError(f"Immediate out of range!! Line number: {line_number_track[line]}")
                    output = i_type_binary(instruction_name, imm, rs , rd)

            elif op_type == "s":
                if (len(arguments) != 2):
                    raise ValueError(f"Invalid number of operands! Line number: {line_number_track[line]}")
                # WEIRD have to break the imm value instruction into 2 halves
                # first 7 bits and then last 5 bits
                rs2 = arguments[0]
                second_part = arguments[1]

                # the immediate value is the part that comes before the brackets start so imm(rs)
                imm_value, r1 = second_part.split('(')

                rs1 = r1.strip(')')

                if rs1 not in REGISTER_FILE or rs2 not in REGISTER_FILE:
                    raise ValueError(f"Register Encoding does not exist. Line number: {line_number_track[line]}")

                try:
                    imm = imm_process(imm_value, line)
                except:
                    raise ValueError(f"Invalid Immediate Format!! Line Number: {line_number_track[line]}")
                
                if ((imm < -(2**11)) or (imm > (2**11 - 1))): #12 bit number 2's complement
                        raise ValueError(f"Immediate out of range!! Line number: {line_number_track[line]}")

                output = s_type_binary(instruction_name, imm, rs1, rs2)

            elif op_type == "b":
                if (len(arguments) != 3):
                    raise ValueError(f"Invalid number of operands! Line number: {line_number_track[line]}")
                
                try:
                    imm = imm_process(arguments[2], line)
                except (KeyError, ValueError):
                    try:
                        imm = labels[arguments[2]] - curr_PC  # Can be negative.
                    except:
                        raise KeyError(f"Label Doesn't Exist!! Line number: {line_number_track[line]}")

                if ((imm < -(2**12)) or (imm > (2**12 - 1))): #13 bit number 2's complement
                        raise ValueError(f"Immediate out of range!! Line number: {line_number_track[line]}")
                rs1 = arguments[0]
                rs2 = arguments[1]

                if rs1 not in REGISTER_FILE or rs2 not in REGISTER_FILE:
                    raise ValueError(f"Register Encoding does not exist. Line number: {line_number_track[line]}")
                
                output = b_type_binary(instruction_name, imm, rs1, rs2)

            elif op_type == "u":
                if (len(arguments) != 2):
                    raise ValueError(f"Invalid number of operands! Line number: {line_number_track[line]}")
                rd = arguments[0]
                imm = arguments[1] # To be encodable in 20 bits
                try:
                    imm = imm_process(imm, line)
                except:
                    raise ValueError(f"Invalid Immediate Format! Line Number: {line_number_track[line]}")
                
                if ((imm < -(2**19)) or (imm > (2**19 - 1))): #12 bit number 2's complement
                        raise ValueError(f"Immediate out of range!! Line number: {line_number_track[line]}")
                
                if rd not in REGISTER_FILE:
                    raise ValueError(f"Register Encoding does not exist. Line number: {line_number_track[line]}")
                output = u_type_binary(instruction_name, imm, rd) #opname, imm, rd

            elif op_type == "j":
                if (len(arguments) != 2):
                    raise ValueError(f"Invalid number of operands! Line number: {line_number_track[line]}")
                try:
                    imm = imm_process(arguments[1], line)
                except:
                    try:
                        imm = labels[arguments[1]] - curr_PC
                    except:
                        raise ValueError(f"Invalid label/immediate! Line Number: {line_number_track[line]}")
                
                rd = arguments[0]

                if rd not in REGISTER_FILE:
                    raise ValueError(f"Register Encoding does not exist. Line number: {line_number_track[line]}")
                
                if ((imm < -(2**20)) or (imm > (2**20 - 1))): #21 bit number 2's complement
                        raise ValueError(f"Immediate out of range!! Line number: {line_number_track[line]}")
                
                output = j_type_binary(instruction_name, imm, rd) #opname imm rd

            elif op_type == "a":
                if (len(arguments) != 0):
                    raise ValueError(f"Invalid number of operands! Line number: {line_number_track[line]}")                
                output = a_type_binary(instruction_name)

            curr_PC += 4
            final_out.append(output)
        except Exception as e:
            print(e)
            sys.exit(1)

    if len(final_out) > 64:
        raise ValueError("Program Memory Exceeded!!")
    
    VirtualHalt = True
    # Virtual Halt :)
    #Assumption is that code reaches here only if the previous part is executed. So obviously, there is no error.
    last_line = new_lines[-1]
    get_line_clone = last_line.replace(",", " ").split()
    instruction_name_clone = get_line_clone[0]
    arguments_clone = get_line_clone[1:]
    op_type_clone = OPERATIONS[instruction_name_clone]["type"]
    if op_type_clone != "b":
        VirtualHalt = False
        raise ValueError(f"Last line is not HALT LINE! Line number: {line_number_track[last_line]}")
    else:
        try:
            imm = imm_process(arguments_clone[2], last_line)
        except:
            imm = labels[arguments_clone[2]] - curr_PC  # Can be negative.
        
        rs1 = arguments_clone[0]
        rs2 = arguments_clone[1]

        if ((rs1 != "zero") or (rs2 != "zero") or (imm != 0)):
            VirtualHalt = False
            raise ValueError(f"Last line not HALT LINE! Line number: {line_number_track[last_line]}")

    if VirtualHalt == True:
        with open(output_file, "w") as f:
            for line in final_out:
                f.write(line + "\n")

if __name__ == "__main__":
    main()
