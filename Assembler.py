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

INST_MAPPING = {
    #r-type instructions --> have to do for all of these like this for quickly getting instruction time optimally

    #OPTION 2 -> make a key r and store all the operations as tuple apply linear search
    #inefficient but easy
    "add" : "r",
    "sub" : "r",
    "sll" : "r",
    "slt" : "r",
    "sltu" : "r",
    "xor" : "r",
    "srl" : "r",
    "or" : "r",
    "and" : "r",


}

OPCODES = {
    #R-type
    #FOR EACH OPERATION WE NEED THE FUNCT3 FUNCT7 AND THE OPCODE HAVE TO FILL THIS TABLE IN
    "add" : {
        "type": "r",
        "opcode": "0110011",
        "funct3": "000",
        "funct7": "0000000"
    },
}


#[31:25] [24:20] [19:15] [14:12] [11:7] [6:0] distribution of every code

def r_type_binary(operation_name , rd , rs1 , rs2):
    #FORMAT IS FUNCT 7 + RS2 + RS1 + FUNCT3 + RD + OPCODE
    return (OPCODES[operation_name]["funct7"] + REGISTER_FILE[rs2] + REGISTER_FILE[rs1] + OPCODES[operation_name]["funct3"]
            + REGISTER_FILE[rd] + OPCODES[operation_name]["opcode"])


def main():
    input_file = "INITALIZE_THIS"
    output_file = "ADD SOME NAME HERE"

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

    #each line has 2 parts
    for line in new_lines:
        get_line = line.replace("," , " ")
        instruction_name = get_line[0]
        arguments = get_line[1:]

        #we can get the OP_TYPE TO FIND OUT THE NUMBER OF ARGUMENTS PASSED

        try:
            op_type = INST_MAPPING[instruction_name]

            if op_type == "r":
                rsd = arguments[0]
                rs1 = arguments[1]
                rs2 = arguments[2]
                output = r_type_binary(instruction_name, rsd, rs1, rs2)
                print(output)

        except:
            #throw some error in STDOUT
            pass

if __name__ == "__main__":
    main()