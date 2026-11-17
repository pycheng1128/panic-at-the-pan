# Preserve this file: MPLAB includes it after its generated build rules.
# Adapted from the working Lab3_Part4 project with the same device/toolchain.
# PIC32MX170F256B debug executive: 0x1FC00490 + 0x760 bytes, ending at
# 0x1FC00BEF. DEVCFG3 starts at 0x1FC00BF0 (KSEG1 alias 0xBFC00BF0).
# The generated reservation includes DEVCFG3; correct only that exact range.
get_property(_score_timer_targets DIRECTORY PROPERTY BUILDSYSTEM_TARGETS)
list(FILTER _score_timer_targets INCLUDE REGEX "^ScoreTimerBench_default_image_")
foreach(_score_timer_image IN LISTS _score_timer_targets)
    get_target_property(_score_timer_options ${_score_timer_image} LINK_OPTIONS)
    if(_score_timer_options)
        list(TRANSFORM _score_timer_options REPLACE
            "^-mreserve=boot@0x1fc00490:0x1fc00bf0$"
            "-mreserve=boot@0x1fc00490:0x1fc00bef")
        set_target_properties(${_score_timer_image} PROPERTIES
            LINK_OPTIONS "${_score_timer_options}")
    endif()
endforeach()
unset(_score_timer_targets)
unset(_score_timer_image)
unset(_score_timer_options)
