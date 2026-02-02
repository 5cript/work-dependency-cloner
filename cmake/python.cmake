function(setup_virtual_python_environment)
  cmake_parse_arguments(
    SETUP_VENV_ARGS "CREATE_VIRTUAL_ENVIRONMENT" "VENV_PATH;REQUIREMENTS_FILE;PYTHON_VERSION"
    "" ${ARGN})

  if(${SETUP_VENV_ARGS_CREATE_VIRTUAL_ENVIRONMENT})
    message(STATUS "Setting up virtual Python environment.")

    find_package(Python3 ${SETUP_VENV_ARGS_PYTHON_VERSION} COMPONENTS Interpreter)
    if(NOT Python3_Interpreter_FOUND)
      message(FATAL_ERROR "Python3 interpreter not found!")
    endif()

    execute_process(COMMAND_ECHO NONE COMMAND "${Python3_EXECUTABLE}" -m venv
                                              "${SETUP_VENV_ARGS_VENV_PATH}")

    # Here is the trick update the environment with VIRTUAL_ENV variable (mimic
    # the activate script)
    set(ENV{VIRTUAL_ENV} "${SETUP_VENV_ARGS_VENV_PATH}")
    # change the context of the search
    set(Python3_FIND_VIRTUALENV FIRST)
    # unset Python3_EXECUTABLE because it is also an input variable (see
    # documentation, Artifacts Specification section)
    unset(Python3_EXECUTABLE)
    # Launch a new search
    find_package(Python3 COMPONENTS Interpreter Development)

    if(NOT Python3_Interpreter_FOUND)
      message(FATAL_ERROR "Python3 interpreter not found.")
    endif()

    # Install pip into the virtual environment
    execute_process(COMMAND_ECHO NONE COMMAND "${Python3_EXECUTABLE}" -m
                                              ensurepip --upgrade)

    # Install the requirements file into the virtual environment
    execute_process(
      COMMAND_ECHO NONE COMMAND "${Python3_EXECUTABLE}" -m pip install -r
                                "${SETUP_VENV_ARGS_REQUIREMENTS_FILE}")
  else()
    message(STATUS "No virtual environment setup requested.")

    find_package(Python3 COMPONENTS Interpreter)
    if(NOT Python3_Interpreter_FOUND)
      message(FATAL_ERROR "Python3 interpreter not found.")
    endif()
  endif()

  # Propagate the Python executable to the parent scope
  set(PYTHON_EXECUTABLE
      "${Python3_EXECUTABLE}"
      PARENT_SCOPE)
endfunction()