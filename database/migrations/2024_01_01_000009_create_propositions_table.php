<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('propositions', function (Blueprint $table) {
            $table->id();
            $table->foreignId('freelancer_id')
                  ->constrained('freelancers')
                  ->onDelete('cascade');
            $table->foreignId('demande_id')
                  ->constrained('demandes')
                  ->onDelete('cascade');
            $table->date('date_proposition');
            $table->boolean('accepted')->default(false);
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('propositions');
    }
};