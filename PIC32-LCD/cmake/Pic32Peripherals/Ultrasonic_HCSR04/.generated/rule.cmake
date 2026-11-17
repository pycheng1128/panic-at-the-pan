# The following functions contains all the flags passed to the different build stages.

set(PACK_REPO_PATH "/Users/pycheng/.mchp_packs" CACHE PATH "Path to the root of a pack repository.")

function(Pic32Peripherals_Ultrasonic_HCSR04_default_XC32_assemble_rule target)
    set(options
        "-g"
        "${ASSEMBLER_PRE}"
        "-mprocessor=32MX170F256B"
        "-Wa,--defsym=__MPLAB_BUILD=1${MP_EXTRA_AS_POST},--defsym=__MPLAB_DEBUG=1,--defsym=__DEBUG=1"
        "-g"
        "-mdfp=${PACK_REPO_PATH}/Microchip/PIC32MX_DFP/1.7.380")
    list(REMOVE_ITEM options "")
    target_compile_options(${target} PRIVATE "${options}")
    target_compile_definitions(${target} PRIVATE "__DEBUG=1")
endfunction()
function(Pic32Peripherals_Ultrasonic_HCSR04_default_XC32_assembleWithPreprocess_rule target)
    set(options
        "-x"
        "assembler-with-cpp"
        "-g"
        "${MP_EXTRA_AS_PRE}"
        "${DEBUGGER_NAME_AS_MACRO}"
        "-mdfp=${PACK_REPO_PATH}/Microchip/PIC32MX_DFP/1.7.380"
        "-mprocessor=32MX170F256B"
        "-Wa,--defsym=__MPLAB_BUILD=1${MP_EXTRA_AS_POST},--defsym=__MPLAB_DEBUG=1,--defsym=__DEBUG=1")
    list(REMOVE_ITEM options "")
    target_compile_options(${target} PRIVATE "${options}")
    target_compile_definitions(${target}
        PRIVATE "__DEBUG"
        PRIVATE "XPRJ_Ultrasonic_HCSR04=Ultrasonic_HCSR04")
endfunction()
function(Pic32Peripherals_Ultrasonic_HCSR04_default_XC32_compile_rule target)
    set(options
        "-g"
        "${CC_PRE}"
        "-x"
        "c"
        "-c"
        "-mprocessor=32MX170F256B"
        "-mdfp=${PACK_REPO_PATH}/Microchip/PIC32MX_DFP/1.7.380")
    list(REMOVE_ITEM options "")
    target_compile_options(${target} PRIVATE "${options}")
    target_compile_definitions(${target}
        PRIVATE "__DEBUG"
        PRIVATE "XPRJ_Ultrasonic_HCSR04=Ultrasonic_HCSR04")
endfunction()
function(Pic32Peripherals_Ultrasonic_HCSR04_default_XC32_compile_cpp_rule target)
    set(options
        "-g"
        "${CC_PRE}"
        "${DEBUGGER_NAME_AS_MACRO}"
        "-mprocessor=32MX170F256B"
        "-frtti"
        "-fexceptions"
        "-fno-check-new"
        "-fenforce-eh-specs"
        "-fno-common"
        "-mdfp=${PACK_REPO_PATH}/Microchip/PIC32MX_DFP/1.7.380")
    list(REMOVE_ITEM options "")
    target_compile_options(${target} PRIVATE "${options}")
    target_compile_definitions(${target}
        PRIVATE "__DEBUG"
        PRIVATE "XPRJ_Ultrasonic_HCSR04=Ultrasonic_HCSR04")
endfunction()
function(Pic32Peripherals_Ultrasonic_HCSR04_dependentObject_rule target)
    set(options
        "-mprocessor=32MX170F256B"
        "-mdfp=${PACK_REPO_PATH}/Microchip/PIC32MX_DFP/1.7.380")
    list(REMOVE_ITEM options "")
    target_compile_options(${target} PRIVATE "${options}")
endfunction()
function(Pic32Peripherals_Ultrasonic_HCSR04_link_rule target)
    set(options
        "-g"
        "${MP_EXTRA_LD_PRE}"
        "${DEBUGGER_OPTION_TO_LINKER}"
        "${DEBUGGER_NAME_AS_MACRO}"
        "-mprocessor=32MX170F256B"
        "-Wl,--defsym=__MPLAB_BUILD=1${MP_EXTRA_LD_POST},--defsym=__MPLAB_DEBUG=1,--defsym=__DEBUG=1,--no-code-in-dinit,--no-dinit-in-serial-mem,-Map=mem.map,--report-mem,--memorysummary,memoryfile.xml"
        "-mdfp=${PACK_REPO_PATH}/Microchip/PIC32MX_DFP/1.7.380")
    list(REMOVE_ITEM options "")
    target_link_options(${target} PRIVATE "${options}")
    target_compile_definitions(${target} PRIVATE "XPRJ_Ultrasonic_HCSR04=Ultrasonic_HCSR04")
endfunction()
