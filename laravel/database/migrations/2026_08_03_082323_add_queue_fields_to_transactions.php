<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    /**
     * Run the migrations.
     */
    public function up(): void
    {
        Schema::table('transactions', function (Blueprint $table) {
            //

            $table->string('queue_status')->default('pending')->after('status');
            $table->string('job_id')->nullable()->after('queue_status');
            $table->timestamp('processed_at')->nullable()->after('job_id');
        });
    }

    /**
     * Reverse the migrations.
     */
    public function down(): void
    {
        Schema::table('transactions', function (Blueprint $table) {
            //

        $table->dropColumn(['queue_status', 'job_id', 'processed_at']);
        });
    }
};
