#!/bin/bash

# Script to generate Python code from proto files

mkdir -p generated

python -m grpc_tools.protoc \
    -I../protos \
    --python_out=./generated \
    --grpc_python_out=./generated \
    ../protos/order.proto ../protos/payment.proto

echo "Proto files generated successfully in ./generated/"
