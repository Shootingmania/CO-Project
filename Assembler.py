import sys

#mapping for the register ABI name to the actual number
REGISTER_FILE = {
    "zero": "00000", "ra": "00001", "sp": "00010", "gp": "00011",
    "tp": "00100", "t0": "00101", "t1": "00110", "t2": "00111",
    "s0": "01000", "fp": "01000", "s1": "01001", "a0": "01010",
    "a1": "01011", "a2": "01100", "a3": "01101", "a4": "01110",
    "a5": "01111", "a6": "10000", "a7": "10001", "s2": "10010",
    "s3": "10011", "s4": "10100", "s5": "10101", "s6": "10110",
    "s7": "10111", "s8": "11000", "s9": "11001", "s10": "11010",
    "s11": "11011", "t3": "11100", "t4": "11101", "t5": "11110",
    "t6": "11111"
}


OPERATIONS = {
    #R-type
    #FOR EACH OPERATION WE NEED THE FUNCT3 FUNCT7 AND THE OPCODE HAVE TO FILL THIS TABLE IN
    "add" : {
        "type": "r",
        "opcode": "0110011",
        "funct3": "000",
        "funct7": "0000000"
    },


}

def convert_to_binary(number , bits):
    number = int(number)
    if number < 0:
        number = (1 << bits) + number
    return format(number, f'0{bits}b')

#[31:25] [24:20] [19:15] [14:12] [11:7] [6:0] distribution of every code

def r_type_binary(operation_name , rd , rs1 , rs2):
    #FORMAT IS FUNCT 7 + RS2 + RS1 + FUNCT3 + RD + OPCODE
    return (OPERATIONS[operation_name]["funct7"] + REGISTER_FILE[rs2] + REGISTER_FILE[rs1] + OPERATIONS[operation_name]["funct3"]
            + REGISTER_FILE[rd] + OPERATIONS[operation_name]["opcode"])


def i_type_binary(operation_name , IMM , rs1 , rd):
    return (IMM + REGISTER_FILE[rs1] + OPERATIONS[operation_name]["funct3"]
            + REGISTER_FILE[rd] + OPERATIONS[operation_name]["opcode"])





def main():
    input_file = sys.argv[1]
    output_file = sys.argv[2]

    with open(input_file, "r") as f:
        initial_lines = f.readlines()

    labels = {}
    PC = 0
    #remove all the other nonsense from the initial lines and clean it up removing blanks also
    new_lines = []
    for line in initial_lines:
        line = line.strip().split("#")[0].strip() #to remove assembly-level comments

        if not line:
            continue

        if ":" in line:
            #then this line must be a label
            parts = line.split(":")
            label = parts[0].strip()
            labels[label] = PC

        else:
            new_lines.append(line)
            PC += 4

    #translate the assembly code to binary logic

    #each line has 2
    final_out = []
    for line in new_lines:
        get_line = line.replace("," , "")
        instruction_name = get_line[0]
        arguments = get_line[1:]

        #we can get the OP_TYPE TO FIND OUT THE NUMBER OF ARGUMENTS PASSED

        try:
            op_type = OPERATIONS[instruction_name]["type"]

            if op_type == "r":
                rsd = arguments[0]
                rs1 = arguments[1]
                rs2 = arguments[2]
                output = r_type_binary(instruction_name, rsd, rs1, rs2)


            elif op_type == "i":
                #if the instruction is lw we have to do something differently
                if instruction_name == "lw":
                    continue
                imm = arguments[2]
                rd = arguments[0]
                rs = arguments[1]
                output = i_type_binary(instruction_name, imm, rd, rs)


            elif op_type == "s":
                #WEIRD have to break the imm value instruction into 2 halves
                #first 7 bits and then last 5 bits
                rs2 = arguments[0]
                second_part = arguments[1]
                #the immediate value is the part that comes before the brackets start so imm(rs)

                


        except:
            #throw some error in STDOUT
            print("ERROR")
            pass

if __name__ == "__main__":
    main()