#!/bin/bash
# Runs once on first container start (mysql entrypoint convention).
# MySQL has already created the `boutique` database and `user` user by this point.

SQL_DIR="/docker/sql"
MYSQL="mysql -uuser -ppass boutique"

echo ">>> Loading schema..."
$MYSQL < "$SQL_DIR/schema.sql"

echo ">>> Loading views..."
$MYSQL < "$SQL_DIR/views.sql"

echo ">>> Loading indexes..."
$MYSQL < "$SQL_DIR/indexes.sql"

echo ">>> Loading routines..."
$MYSQL < "$SQL_DIR/routines.sql"

echo ">>> Loading procedures..."
$MYSQL < "$SQL_DIR/procedures.sql"

# echo ">>> Loading sample data..."
# $MYSQL < "$SQL_DIR/data.sql"

# echo ">>> Loading full data..."
# $MYSQL < "$SQL_DIR/data_full.sql"

echo ">>> DB init done."
