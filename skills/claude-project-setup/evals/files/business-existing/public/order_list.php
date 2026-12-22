<?php
// �󒍈ꗗ
require_once __DIR__ . '/../inc/db.php';
require_once __DIR__ . '/../inc/auth.php';
check_role('sales');
$rows = db_query('SELECT * FROM t_order WHERE del_flg = 0');
