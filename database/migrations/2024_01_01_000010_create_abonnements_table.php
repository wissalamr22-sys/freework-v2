<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('abonnements', function (Blueprint $table) {
            $table->id();
            $table->foreignId('utilisateur_id')
                  ->constrained('utilisateurs')
                  ->onDelete('cascade');
            $table->enum('user_type', ['client', 'freelancer']);
            $table->enum('type', ['gratuit', 'plus', 'premium'])->default('gratuit');
            $table->date('date_debut');
            $table->date('date_fin');
            $table->decimal('prix', 10, 2)->default(0);
            $table->boolean('actif')->default(true);
            $table->string('recu_image')->nullable();
            $table->enum('statut_paiement', ['en_attente', 'confirme', 'rejete'])
                  ->default('en_attente');
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('abonnements');
    }
};