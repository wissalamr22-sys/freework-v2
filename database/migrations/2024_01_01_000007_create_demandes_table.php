<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('demandes', function (Blueprint $table) {
            $table->id();
            $table->foreignId('client_id')
                  ->constrained('clients')
                  ->onDelete('cascade');
            $table->text('description');
            $table->date('date_publication');
            $table->date('deadline')->nullable();
            $table->decimal('budget', 10, 2)->nullable();
            $table->date('date_expiration')->nullable();
            $table->enum('statut', ['ouverte', 'en_cours', 'fermee'])->default('ouverte');
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('demandes');
    }
};