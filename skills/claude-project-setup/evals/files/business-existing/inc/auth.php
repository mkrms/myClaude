<?php
function check_role($role) {
    if (!in_array($role, $_SESSION['roles'] ?? [], true)) { http_response_code(403); exit; }
}
