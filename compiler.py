import sys

Trans_Diagram = [[0 for j in range(23)] for i in range(7)]
token = 0
word = ''
infile = ''
outfile = ''
line = 1
cimpleWords = ["program", "declare", "if", "else", "while", "switchcase", "forcase", "incase", "case", "default", "not", "and", "or", "function", "procedure", "call", "return", "in", "inout", "input", "print"]

Quad_list = []
counter = 0

programName = ''

Variable_List = []

Scope_list = []

returnUsed = False

def init():
    Trans_Diagram[0][0] = 0
    Trans_Diagram[0][1] = 1
    Trans_Diagram[0][2] = 2
    Trans_Diagram[0][3] = '+tk'
    Trans_Diagram[0][4] = '-tk'
    Trans_Diagram[0][5] = '*tk'
    Trans_Diagram[0][6] = '/tk'
    Trans_Diagram[0][7] = 3
    Trans_Diagram[0][8] = '=tk'
    Trans_Diagram[0][9] = 4
    Trans_Diagram[0][10] = 5
    Trans_Diagram[0][11] = ',tk'
    Trans_Diagram[0][12] = ';tk'
    Trans_Diagram[0][13] = '.tk'
    Trans_Diagram[0][14] = '(tk'
    Trans_Diagram[0][15] = ')tk'
    Trans_Diagram[0][16] = '[tk'
    Trans_Diagram[0][17] = ']tk'
    Trans_Diagram[0][18] = '{tk'
    Trans_Diagram[0][19] = '}tk'
    Trans_Diagram[0][20] = 6
    Trans_Diagram[0][21] = 'eoftk'
    Trans_Diagram[0][22] = 'errortk'
    
    for i in range(23):
        Trans_Diagram[1][i] = 'idtk'
    Trans_Diagram[1][1] = 1
    Trans_Diagram[1][2] = 1
    
    for i in range(23):
        Trans_Diagram[2][i] = 'integertk'
    Trans_Diagram[2][2] = 2
    
    for i in range(23):
        Trans_Diagram[3][i] = '<tk'
    Trans_Diagram[3][8] = '<=tk'
    Trans_Diagram[3][9] = '<>tk'
    
    for i in range(23):
        Trans_Diagram[4][i] = '>tk'
    Trans_Diagram[4][8] = '>=tk'
    
    for i in range(23):
        Trans_Diagram[5][i] = 'error2tk'
    Trans_Diagram[5][8] = ':=tk'    
    
    for i in range(23):
        Trans_Diagram[6][i] = 6
    Trans_Diagram[6][20] = 0    
    Trans_Diagram[6][21] = 'errortk'    
    
def mapCharacter(ch):
    if ch == ' ' or ch == '\t' or ch == '\n':
        return 0
    if (ch >= 'a' and ch <= 'z') or (ch >= 'A' and ch <= 'Z'):
        return 1
    if ch >= '0' and ch <= '9':
        return 2
    
    otherSymbols = ['+', '-', '*', '/', '<', '=', '>', ':', ',', ';', '.', '(', ')', '[', ']', '{', '}', '#', '']
    
    if ch in otherSymbols:
        return 3 + otherSymbols.index(ch)
    else:
        return 22
    

def lex():
    global word, token, infile, line
    
    state = 0
    word = ''
    
    while True:
        ch = infile.read(1)
        word = word + ch
        col = mapCharacter(ch)
        
        if ch == '\n':
            line = line + 1
        state = Trans_Diagram[state][col]
        if str(state).endswith('tk'):
            token = state
            
            if len(word) > 31:
                print(str(line) + ": Error: word has more than 30 characters")
                exit(0)
                
            if token == 'idtk' or token == 'integertk' or token == '>tk' or token == '<tk':
                word = word[0:-1]
                infile.seek(infile.tell()-1, 0)
                if ch == '\n':
                    line = line - 1
                if token == 'idtk':
                    if word in cimpleWords:
                        token = word + 'tk'
                if token == 'integertk':
                    if int(word) > 2**32 -1:
                        print(str(line) + ": Error: integer is out of range")
                        exit(0)
                        
            elif token == 'errortk':
                if col == 21:
                    print(str(line) + ": Error: eof inside comments")
                    exit(0)
                elif col == 22:
                    print(str(line) + ": Error: unsupported character")
                    exit(0)
            elif token == 'error2tk':
                print(str(line) + ": Error: : without =")
                exit(0)
            return
        elif state == 0:
            word = ''

def synt():
   lex() 
   program()
   
def program():
    global programName
    if token == 'programtk':
        lex()
        if token == 'idtk':
            programName = word
            addScope(programName)
            lex()
            block(programName)
            if token != '.tk':
                print(str(line) + ": Error: every program ends with fullstop")
                exit(0)
        else:
            print(str(line) + ": Error: program has no name")
            exit(0)
    else:
        print(str(line) + ": Error: every program starts with program")
        exit(0)
        
def block(blockName):
    global programName, Scope_list, returnUsed
    
    if token == '{tk':
        lex()
        declarations()
        subprograms()
        
        if blockName != programName:
            Scope_list[1][2][len(Scope_list[1][2])-1][2] = nextquad()
        
        entity = findEntity(blockName)
        
        returnUsed = False
        
        genquad("begin block", blockName, "_", "_")
        blockstatements()
        
        if blockName == programName:
             genquad("halt", "_", "_", "_")
             if returnUsed == True:
                print(str(line) + ": Error: every program must not have a return")
                exit(0)
        else:
            if entity[1] == 'functiontk' and returnUsed == False:
                print(str(line) + ": Error: every function must have at least one return")
                exit(0)
            elif entity[1] == 'proceduretk' and returnUsed == True:
                print(str(line) + ": Error: every procedure must not have a return")
                exit(0)
        
        genquad("end block", blockName, "_", "_")
        if blockName != programName:
            Scope_list[1][2][len(Scope_list[1][2])-1][3] = Scope_list[0][3]
        printScope_list()
        removeScope()

        if token == '}tk':
            lex()
        else:
            print(str(line) + ": Error: block ends with }")
            exit(0)
    else:
        print(str(line) + ": Error: block start with {")
        exit(0)

def declarations():
    while token == 'declaretk':
        lex()
        varlist()
        if token == ';tk':
            lex()
        else:
            print(str(line) + ": Error: declare ends with ;")
            exit(0)
            
def varlist():
    if token == 'idtk':
        Variable_List.append(word)
        addEntity([word, 'Variable'])
        lex()
        while token == ',tk':
            lex()
            if token == 'idtk':
                Variable_List.append(word)
                addEntity([word, 'Variable'])
                lex()
            else:
                print(str(line) + ": Error: need variable after ,")
                exit(0)
    
def subprograms():
    while token == 'functiontk' or token == 'proceduretk':
        t = token
        lex()
        subprogram(t)

def subprogram(t):
    if token == 'idtk':
        subprogramName = word
        addEntity([subprogramName, t])
        addScope(subprogramName)
        lex()
        if token == '(tk':
            lex()
            formalparlist()
            if token == ')tk':
                lex()
                block(subprogramName)
            else:
                print(str(line) + ": Error: need ) at end of formalparlist")
                exit(0) 
        else:
            print(str(line) + ": Error: need (  before formalparlist")
            exit(0)
    else:
        print(str(line) + ": Error: subprogram has no name")
        exit(0)

def formalparlist():
    if token == 'intk' or token == 'inouttk':
        formalparitem()
        while token == ',tk':
            lex()
            formalparitem()
    
def formalparitem():
    if token == 'intk' or token == 'inouttk':
        t = token
        lex()
        if token == 'idtk':
            addEntity([word, "parameter " + t])
            lex()
        else:
            print(str(line) + ": Error: parameter has no name")
            exit(0)
    else:
        print(str(line) + ": Error: parameter has no type")
        exit(0)
        
def statements():
    if token == '{tk':
        lex()
        statement()
        while token == ';tk':
            lex()
            statement()
        if token == '}tk':
            lex()
        else:
            print(str(line) + ": Error: statements end with }")
            exit(0)
            
    else:
        statement()
        if token == ';tk':
            lex()
        else:
            print(str(line) + ": Error: statement ends with ;")
            exit(0)

def blockstatements():
    statement()
    while token == ';tk':
        lex()
        statement()

def statement():
    if token == 'idtk':
        left = word
        lex()
        assignStat(left)
    elif token == 'iftk':
        lex()
        ifStat()
    elif token == 'whiletk':
        lex()
        whileStat()
    elif token == 'switchcasetk':
        lex()
        switchcaseStat()
    elif token == 'forcasetk':
        lex()
        forcaseStat()
    elif token == 'incasetk':
        lex()
        incaseStat()
    elif token == 'calltk':
        lex()
        callStat()
    elif token == 'returntk':
        lex()
        returnStat()
    elif token == 'inputtk':
        lex()
        inputStat()
    elif token == 'printtk':
        lex()
        printStat()
        
def assignStat(left):
    entity = findEntity(left)
    if len(entity) == 0:
        print(str(line) + ": Error: id not declared")
        exit(0)
    if entity[1] == 'functiontk' or entity[1] == 'proceduretk':
        print(str(line) + ": Error: you can' t use a function/procedure left of :=")
        exit(0)
        
    if token == ':=tk':
        lex()
        place = expression()
        genquad(":=", place, "_", left)
    else:
        print(str(line) + ": Error: need := after id")
        exit(0)


def ifStat():
    if token == '(tk':
        lex()
        true, false = condition()
        if token == ')tk':
            lex()
            backpatch(true, nextquad())
            statements()
            
            jumpList = makelist(nextquad())
            genquad("jump", "_", "_", "_")
            backpatch(false, nextquad())
            elsepart()
            backpatch(jumpList, nextquad())
            
        else:
            print(str(line) + ": Error: need ) after condition")
            exit(0)
    else:
        print(str(line) + ": Error: need ( after if")
        exit(0)

def elsepart():
    if token == 'elsetk':
        lex()
        statements()


def whileStat():
    label = nextquad()
    if token == '(tk':
        lex()
        true, false = condition()
        if token == ')tk':
            lex()
            backpatch(true, nextquad())
            statements()
            genquad("jump", "_", "_", label)
            backpatch(false, nextquad())
        else:
            print(str(line) + ": Error: need ) after condition")
            exit(0)
    else:
        print(str(line) + ": Error: need ( after while")
        exit(0)   


def switchcaseStat():
    jump = emptylist()
    while token == 'casetk':
        lex()
        if token == '(tk':
            lex()
            true, false = condition()
            if token == ')tk':
                lex()
                backpatch(true, nextquad())
                statements()
                j = makelist(nextquad())
                genquad("jump", "_", "_", "_")
                jump = merge(jump, j)
                backpatch(false, nextquad())
            else:
                print(str(line) + ": Error: need ) after condition")
                exit(0)
        else:
            print(str(line) + ": Error: need ( after case")
            exit(0) 
    
    if token == 'defaulttk':
        lex()
        statements()
        backpatch(jump, nextquad())
    else:
        print(str(line) + ": Error: need default after cases or switchcase")
        exit(0) 
        

def forcaseStat():
    label = nextquad()
    while token == 'casetk':
        lex()
        if token == '(tk':
            lex()
            true, false = condition()
            if token == ')tk':
                lex()
                backpatch(true, nextquad())
                statements()
                genquad("jump", "_", "_", label)
                backpatch(false, nextquad())
            else:
                print(str(line) + ": Error: need ) after condition")
                exit(0)
        else:
            print(str(line) + ": Error: need ( after case")
            exit(0) 
    
    if token == 'defaulttk':
        lex()
        statements()
    else:
        print(str(line) + ": Error: need default after cases or forcase")
        exit(0) 
        


def incaseStat():
    label = nextquad()
    flag = newtemp()
    genquad(":=", "0", "_", flag)
    while token == 'casetk':
        lex()
        if token == '(tk':
            lex()
            true, false = condition()
            if token == ')tk':
                lex()
                backpatch(true, nextquad())
                genquad(":=", "1", "_", flag)
                statements()
                backpatch(false, nextquad())
            else:
                print(str(line) + ": Error: need ) after condition")
                exit(0)
        else:
            print(str(line) + ": Error: need ( after case")
            exit(0) 
    
    genquad("=", "1", flag, label)
    
        
def returnStat():
    global returnUsed
    
    returnUsed = True
    
    if token == '(tk':
        lex()
        place = expression()
        genquad("retv", place, "_", "_")
        if token == ')tk':
            lex()
        else:
            print(str(line) + ": Error: need ) after expression")
            exit(0)
    else:
        print(str(line) + ": Error: need ( after return")
        exit(0) 
        
def callStat():
    if token == 'idtk':
        procedureName = word
        entity = findEntity(procedureName)
        if len(entity) == 0:
            print(str(line) + ": Error: procedure not declared")
            exit(0)
        
        if entity[1] != 'proceduretk':
            print(str(line) + ": Error: called object is not a procedure")
            exit(0)
        lex()
        if token == '(tk':
            lex()
            actualparlist()
            genquad("call", procedureName, "_", "_")
            if token == ')tk':
                lex()
            else:
                print(str(line) + ": Error: need ) after actualparlist")
                exit(0)
        else:
            print(str(line) + ": Error: need ( after procedure name")
            exit(0) 
    else:
        print(str(line) + ": Error: need procedure name")
        exit(0) 

def printStat():
    if token == '(tk':
        lex()
        place = expression()
        genquad("out", place, "_", "_")
        if token == ')tk':
            lex()
        else:
            print(str(line) + ": Error: need ) after expression")
            exit(0)
    else:
        print(str(line) + ": Error: need ( after print")
        exit(0) 

def inputStat():
    if token == '(tk':
        lex()
        if token == 'idtk':
            entity = findEntity(word)
            if len(entity) == 0:
                print(str(line) + ": Error: id not declared")
                exit(0)

            if entity[1] == 'functiontk' or entity[1] == 'proceduretk':
                print(str(line) + ": Error: you can' t use a function/procedure in input")
                exit(0)
                
            genquad("inp", word, "_", "_")
            lex()
            if token == ')tk':
                lex()
            else:
                print(str(line) + ": Error: need ) after id")
                exit(0)
        else:
            print(str(line) + ": Error: need id after (")
            exit(0)
    else:
        print(str(line) + ": Error: need ( after input")
        exit(0) 
        
def condition():
    true, false = boolterm()
    while token == 'ortk':
        lex()
        backpatch(false, nextquad())
        true2, false2 = boolterm()
        
        true = merge(true, true2)
        false = false2
    return true, false

def boolterm():
    true, false = boolfactor()
    while token == 'andtk':
        lex()
        backpatch(true, nextquad())
        
        true2, false2 = boolfactor()
        
        true = true2
        false = merge(false, false2)
    return true, false

def boolfactor():
    if token == 'nottk':
        lex()
        if token == '[tk':
            lex()
            true, false = condition()
            if token == ']tk':
                lex()
                return false, true
            else:
                print(str(line) + ": Error: need ] after condition")
                exit(0)
        else:
            print(str(line) + ": Error: need [ after not")
            exit(0)
    elif token == '[tk':
        lex()
        true, false = condition()
        if token == ']tk':
            lex()
            return true, false
        else:
            print(str(line) + ": Error: need ] after condition")
            exit(0)
    else:
        place = expression()
        if token in ['=tk', '<=tk', '>=tk', '>tk', '<tk', '<>tk']:
            t = token
            lex()
        else:
            print(str(line) + ": Error: need relational operator after expression")
            exit(0)
        place2 = expression()
        
        true = makelist(nextquad())
        if t == '=tk':
            genquad("=", place, place2, "_")
        elif t == '<=tk':
            genquad("<=", place, place2, "_")
        elif t == '>=tk':
            genquad(">=", place, place2, "_")
        elif t == '>tk':
            genquad(">", place, place2, "_")
        elif t == '<tk':
            genquad("<", place, place2, "_")
        elif t == '<>tk':
            genquad("<>", place, place2, "_")
            
        false = makelist(nextquad())
        genquad("jump", "_", "_", "_")
        
        return true, false
def actualparlist():
    if token == 'intk' or token == 'inouttk':
        actualparitem()
        while token == ',tk':
            lex()
            actualparitem()
    
def actualparitem():
    if token == 'intk':
        lex()
        place = expression()
        genquad("par", place, "CV", "_")
    elif token == 'inouttk':
        lex()
        if token == 'idtk':
            entity = findEntity(word)
            if len(entity) == 0:
                print(str(line) + ": Error: id not declared")
                exit(0)
            if entity[1] == 'functiontk' or entity[1] == 'proceduretk':
                print(str(line) + ": Error: you can' t use a function/procedure for REF parameter")
                exit(0)
                
            genquad("par", word, "REF", "_")
            lex()
        else:
            print(str(line) + ": Error: parameter has no name")
            exit(0)
    else:
        print(str(line) + ": Error: parameter has no type")
        exit(0)
 
 
def expression():
    optionalSign()
    place = term()
    
    while token == '+tk' or token == '-tk':
        t = token
        lex()
        place2 = term()
        w = newtemp()
        if t == '+tk':
            genquad("+", place, place2, w)
        else:
            genquad("-", place, place2, w)
        place = w
    return place

def term():
    place = factor()
    while token == '*tk' or token == '/tk':
        t = token
        lex()
        place2 = factor()
        
        w = newtemp()
        if t == '*tk':
            genquad("*", place, place2, w)
        else:
            genquad("/", place, place2, w)
        place = w
    return place
        
def factor():
    if token == 'integertk':
        place = word
        lex()
        return place
    elif token == '(tk':
        lex()
        place = expression()
        if token == ')tk':
            lex()
            return place
        else:
            print(str(line) + ": Error: need ) after expression")
            exit(0)
    elif token == 'idtk':
        place = word
        lex()
        retType = idtail()
        entity = findEntity(place)
        if len(entity) == 0:
            print(str(line) + ": Error: id not declared")
            exit(0)
        
        if retType != "nocall":
            genquad("call", place, "_", "_")
            place = retType
            if entity[1] != 'functiontk':
                print(str(line) + ": Error: called object is not a function")
                exit(0)
        else:
            if entity[1] == 'functiontk':
                print(str(line) + ": Error: you can' t use a function without ()")
                exit(0)
            if entity[1] == 'proceduretk':
                print(str(line) + ": Error: you can' t use a procedure inside expression")
                exit(0)
        return place
    else:
        print(str(line) + ": Error: need integer, id or ( for expression")
        exit(0)

def idtail():
    if token == '(tk':
        lex()
        actualparlist()
        w = newtemp()
        genquad("par", w, "RET", "_")
        if token == ')tk':
            lex()
            return w
        else:
            print(str(line) + ": Error: need ) after actualparlist")
            exit(0)
    else:
        return "nocall"
        

def optionalSign():
    if token == '+tk' or token == '-tk':
        lex()


def nextquad():
    return len(Quad_list)

def newtemp():
    global counter
    counter = counter + 1
    temp = 'T_' + str(counter)
    Variable_List.append(temp)
    addEntity([temp, "Temp variable"])
    return temp

def genquad(op, x, y, z):
    global Quad_list
    newQuad = [nextquad(), op, x, y, z]
    Quad_list = Quad_list + [newQuad]

def emptylist():
    return []

def makelist(x):
    return [x]

def merge(l1, l2):
    l1 = l1 + l2
    return l1

def backpatch(l1, labelZ):
    for label in l1:
        Quad_list[label][4] = labelZ

def printInt():
    global Quad_list
    
    for Quad in Quad_list:
        outfile.write(str(Quad) + "\n")

def printC():
    global Quad_list
    
    outfile2.write("#include <stdio.h>\n")
    outfile2.write("int main(){\n")
    for variable in  Variable_List:
        outfile2.write("\tint " + variable + ";\n")
    for Quad in Quad_list:
        outfile2.write("L"+str(Quad[0])+":\n\t")
        if Quad[1] == "jump":
            outfile2.write("goto L" + str(Quad[4]))
        elif Quad[1] == "inp":
            outfile2.write('scanf("%d", &' + str(Quad[2]) + ")")
        elif Quad[1] == "out":
            outfile2.write('printf("%d", ' + str(Quad[2]) + ")")
        elif Quad[1] == ":=":
            outfile2.write(Quad[4] + " = " + Quad[2]); 
        elif Quad[1] == "+":
            outfile2.write(Quad[4] + " = " + Quad[2] + " + " + Quad[3]);
        elif Quad[1] == "-":
            outfile2.write(Quad[4] + " = " + Quad[2] + " - " + Quad[3]);
        elif Quad[1] == "*":
            outfile2.write(Quad[4] + " = " + Quad[2] + " * " + Quad[3]);
        elif Quad[1] == "/":
            outfile2.write(Quad[4] + " = " + Quad[2] + " / " + Quad[3]);
        elif Quad[1] == "=":
            outfile2.write("if(" + Quad[2] + " == " + Quad[3] + ") goto L" + str(Quad[4]));
        elif Quad[1] == "<":
            outfile2.write("if(" + Quad[2] + " < " + Quad[3] + ") goto L" + str(Quad[4]));
        elif Quad[1] == ">":
            outfile2.write("if(" + Quad[2] + " > " + Quad[3] + ") goto L" + str(Quad[4]));
        elif Quad[1] == ">=":
            outfile2.write("if(" + Quad[2] + " >= " + Quad[3] + ") goto L" + str(Quad[4]));
        elif Quad[1] == "<=":
            outfile2.write("if(" + Quad[2] + " <= " + Quad[3] + ") goto L" + str(Quad[4]));
        elif Quad[1] == "<>":
            outfile2.write("if(" + Quad[2] + " != " + Quad[3] + ") goto L" + str(Quad[4]));
  
        outfile2.write("; //" + str(Quad) + "\n")
    outfile2.write("}\n")
    

def addScope(name):
    global Scope_list
    
    scope = [len(Scope_list), name, [], 12]
    
    Scope_list = [scope] + Scope_list
    
def removeScope():
    global Scope_list, outfile4, start
    
    numPar = 0
    num = start-1
    for Quad in Quad_list[start : ]:
        num += 1
        outfile4.write("L"+str(Quad[0])+":\n\t")
        if Quad[1] == "jump":
            outfile4.write("j L" + str(Quad[4]) +"\n")
        elif Quad[1] == "inp":
            outfile4.write("li a7, 5\n")
            outfile4.write("ecall\n")
            outfile4.write("mv t1, a0\n")
            storerv(1, Quad[2])
        elif Quad[1] == "out":
            loadvr(Quad[2], 1)
            outfile4.write("mv a0, t1\n")
            outfile4.write("li a7, 1\n")
            outfile4.write("ecall\n")
            outfile4.write("la a0, str_nl\n")
            outfile4.write("li a7, 4\n")
            outfile4.write("ecall\n")
        elif Quad[1] == ":=":
            loadvr(Quad[2], 1)
            storerv(1, Quad[4])
        elif Quad[1] == "+":
            loadvr(Quad[2], 1)
            loadvr(Quad[3], 2)
            outfile4.write("add t1, t1, t2\n");
            storerv(1, Quad[4])
        elif Quad[1] == "-":
            loadvr(Quad[2], 1)
            loadvr(Quad[3], 2)
            outfile4.write("sub t1, t1, t2\n");
            storerv(1, Quad[4])
        elif Quad[1] == "*":
            loadvr(Quad[2], 1)
            loadvr(Quad[3], 2)
            outfile4.write("mul t1, t1, t2\n");
            storerv(1, Quad[4])
        elif Quad[1] == "/":
            loadvr(Quad[2], 1)
            loadvr(Quad[3], 2)
            outfile4.write("div t1, t1, t2\n");
            storerv(1, Quad[4])
        elif Quad[1] == "=":
            loadvr(Quad[2], 1)
            loadvr(Quad[3], 2)
            outfile4.write("beq t1, t2, L" + str(Quad[4])+ "\n");
        elif Quad[1] == "<":
            loadvr(Quad[2], 1)
            loadvr(Quad[3], 2)
            outfile4.write("blt t1, t2, L" + str(Quad[4])+ "\n");
        elif Quad[1] == ">":
            loadvr(Quad[2], 1)
            loadvr(Quad[3], 2)
            outfile4.write("bgt t1, t2, L" + str(Quad[4])+ "\n");
        elif Quad[1] == ">=":
            loadvr(Quad[2], 1)
            loadvr(Quad[3], 2)
            outfile4.write("bge t1, t2, L" + str(Quad[4])+ "\n");
        elif Quad[1] == "<=":
            loadvr(Quad[2], 1)
            loadvr(Quad[3], 2)
            outfile4.write("ble t1, t2, L" + str(Quad[4])+ "\n");
        elif Quad[1] == "<>":
            loadvr(Quad[2], 1)
            loadvr(Quad[3], 2)
            outfile4.write("bne t1, t2, L" + str(Quad[4])+ "\n");
        elif Quad[1] == "halt":
            outfile4.write("li a0, 0\n")
            outfile4.write("li a7, 93\n")
            outfile4.write("ecall\n")
        elif Quad[1] == "begin block" and len(Scope_list) - 1 == 0:
            outfile4.write("Lmain:\n")
            outfile4.write("addi sp, sp, " + str(Scope_list[0][3]) + "\n")
            outfile4.write("mv gp, sp\n")
        elif Quad[1] == "begin block" and len(Scope_list) - 1 != 0:
            outfile4.write("sw ra, (sp)\n")
        elif Quad[1] == "end block" and len(Scope_list) - 1 != 0:
            outfile4.write("lw ra, (sp)\n")
            outfile4.write("jr ra\n")
        elif Quad[1] == "retv":
            loadvr(Quad[2], 1)
            outfile4.write("lw t0, -8(sp)\n")
            outfile4.write("sw t1, (t0)\n")
        elif Quad[1] == "par":
            if numPar == 0:
                for Quad1 in Quad_list[num:]:
                    if Quad1[1] == "call":
                        entity = findEntity(Quad1[2])
                        break
                outfile4.write("addi fp, sp, " + str(entity[3]) + "\n")
            if Quad[3] == "CV":
                pos = -(12+4*numPar)
                loadvr(Quad[2], 0)
                outfile4.write("sw t0, " + str(pos) + "(fp)\n")
                numPar += 1
            elif Quad[3] == "REF":
                nestingLevel = findEntityNestingLevel(Quad[2])
                entity = findEntity(Quad[2])
                pos = -(12+4*numPar)
                if nestingLevel == len(Scope_list) - 1:
                    if entity[1] == "parameter inouttk":
                        outfile4.write("lw t0, -" + str(entity[2]) + "(sp)\n")
                        outfile4.write("sw t0, " + str(pos) + "(fp)\n")
                    else:
                        outfile4.write("addi t0, sp, -" + str(entity[2]) + "\n")
                        outfile4.write("sw t0, " + str(pos) + "(fp)\n")
                else:
                    if entity[1] == "parameter inouttk":
                        gnlvcode(Quad[2])
                        outfile4.write("lw t0, (t0)\n")
                        outfile4.write("sw t0, " + str(pos) + "(fp)\n")
                    else:
                        gnlvcode(Quad[2])
                        outfile4.write("sw t0, " + str(pos) + "(fp)\n")
                numPar += 1
            elif Quad[3] == "RET":
                entity = findEntity(Quad[2])
                outfile4.write("addi t0, sp, -" +str(entity[2]) + "\n")
                outfile4.write("sw t0, -8(fp)\n")
                numPar += 1
        elif Quad[1] == "call":
            numPar = 0
            entity = findEntity(Quad[2])
            outfile4.write("sw sp, -4(fp)\n")
            outfile4.write("addi sp, sp, " + str(entity[3]) + "\n")
            outfile4.write("jal L" + str(entity[2]) + "\n")
            outfile4.write("addi sp, sp, -" + str(entity[3]) + "\n")
            
            
            
        
    outfile4.write("\n")
    start = len(Quad_list)
    Scope_list = Scope_list[1:len(Scope_list)]
 
def addEntity(entity):
    global Scope_list
    
    scope = Scope_list[0]
    for ent in scope[2]:
        if ent[0] == entity[0]:
            print(str(line) + ": Error: "+entity[0] + " is already defined as " + ent[1] + " in this scope")
            exit(0)
    if entity[1] != "functiontk" and entity[1] != "proceduretk":
        if entity[1] == "parameter intk" or entity[1] == "parameter inouttk":
            Scope_list[1][2][len(Scope_list[1][2])-1][4] = Scope_list[1][2][len(Scope_list[1][2])-1][4] + [entity[1]]
        entity = entity + [Scope_list[0][3]]
        Scope_list[0][3] += 4
    else:
        entity = entity + ["_", "_", []]
    
    Scope_list[0][2] = Scope_list[0][2] + [entity]
    
def printScope_list():
    global outfile3
    
    outfile3.write("\n")
    for scope in Scope_list:
        outfile3.write(str(scope[0]) + " " + scope[1] + "(" +str(scope[3]) + ")\n")
        for entity in scope[2]:
           outfile3.write("\t" + str(entity))
    outfile3.write("\n")

def findEntity(name):
    global Scope_list
    
    for scope in Scope_list:
        for ent in scope[2]:
            if ent[0] == name:
                return ent
    return []

def findEntityNestingLevel(name):
    global Scope_list
    
    for scope in Scope_list:
        for ent in scope[2]:
            if ent[0] == name:
                return scope[0]
        
    return -1

def gnlvcode(v):
    global outfile4, Scope_list
    
    entity = findEntity(v)
    nestingLevel = findEntityNestingLevel(v)
    
    outfile4.write("lw t0, -4(sp)\n")
    for i in range(len(Scope_list)-1 - nestingLevel - 1):
        outfile4.write("lw t0, -4(t0)\n")
    outfile4.write("addi t0, t0, -" + str(entity[2]) + "\n")

def loadvr(v, r):
    global outfile4, Scope_list
    
    entity = findEntity(v)
    nestingLevel = findEntityNestingLevel(v)
    
    if len(entity) == 0:
        outfile4.write("li t"+ str(r) + ", " + str(v) + "\n")
    elif nestingLevel == 0:
        outfile4.write("lw t" + str(r) + ", -" + str(entity[2]) + "(gp)\n")
    elif nestingLevel == len(Scope_list) -1:
        if(entity[1] == 'parameter inouttk'):
            outfile4.write("lw t0, -" + str(entity[2]) + "(sp)\n")
            outfile4.write("lw t" + str(r) + ", (t0)\n")
        else:
            outfile4.write("lw t" + str(r) + ", -" + str(entity[2]) + "(sp)\n")
    else:
        if(entity[1] == 'parameter inouttk'):
            gnlvcode(v)
            outfile4.write("lw t0, (t0)\n")
            outfile4.write("lw t" + str(r) + ", (t0)\n")
        else:
            gnlvcode(v)
            outfile4.write("lw t" + str(r) + ", (t0)\n")

def storerv(r, v):
    global outfile4, Scope_list
    
    entity = findEntity(v)
    nestingLevel = findEntityNestingLevel(v)
    
    if nestingLevel == 0:
        outfile4.write("sw t" + str(r) + ", -" + str(entity[2]) + "(gp)\n")
    elif nestingLevel == len(Scope_list) -1:
        if(entity[1] == 'parameter inouttk'):
            outfile4.write("lw t0, -" + str(entity[2]) + "(sp)\n")
            outfile4.write("sw t" + str(r) + ", (t0)\n")
        else:
            outfile4.write("sw t" + str(r) + ", -" + str(entity[2]) + "(sp)\n")
    else:
        print(v)
        print(Scope_list[0])
        if(entity[1] == 'parameter inouttk'):
            gnlvcode(v)
            outfile4.write("lw t0, (t0)\n")
            outfile4.write("sw t" + str(r) + ", (t0)\n")
        else:
            gnlvcode(v)
            outfile4.write("sw t" + str(r) + ", (t0)\n")
        
init()
infile = open(sys.argv[1], "r")
outfile = open(sys.argv[1][0:-2] + "int", "w")
outfile2 = open(sys.argv[1][0:-2] + "c", "w")
outfile3 = open(sys.argv[1][0:-2] + "symb", "w")
outfile4 = open(sys.argv[1][0:-2] + "asm", "w")
outfile4.write(".data\n")
outfile4.write("str_nl: .asciz \"\\n\"\n")
outfile4.write(".text\n")
outfile4.write("j Lmain\n")
start = 0

synt()

printInt()
printC()
outfile3.close()
