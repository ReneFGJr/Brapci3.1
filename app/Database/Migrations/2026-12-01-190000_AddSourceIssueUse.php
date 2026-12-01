<?php

namespace App\Database\Migrations;

use CodeIgniter\Database\Migration;

class AddSourceIssueUse extends Migration
{
    public function up()
    {
        $table = $this->db->escapeIdentifiers($this->db->prefixTable('source_issue'));
        $column = $this->db->query("SHOW COLUMNS FROM {$table} WHERE Field = 'is_source_issue'")->getRowArray();

        $this->forge->addColumn('source_issue', [
            'is_source_issue_use' => [
                'type' => $column['Type'],
                'null' => true,
                'default' => null,
                'after' => 'is_source_issue',
            ],
        ]);
    }

    public function down()
    {
        $this->forge->dropColumn('source_issue', 'is_source_issue_use');
    }
}
