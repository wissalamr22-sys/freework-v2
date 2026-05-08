<?php

namespace Database\Seeders;

use Illuminate\Database\Seeder;
use App\Models\Utilisateur;
use App\Models\Client;
use App\Models\Freelancer;
use App\Models\Demande;
use App\Models\Proposition;
use Illuminate\Support\Facades\Hash;

class TestEvalSeeder extends Seeder
{
    public function run()
    {
        // 1. Get the freelancer "Ahmed Zitouni" (id 1)
        $freelancer = Freelancer::find(1);
        if (!$freelancer) {
            echo "Freelancer Ahmed Zitouni not found!\n";
            return;
        }

        // 2. Create some fake clients
        $clients = [];
        for ($i = 1; $i <= 3; $i++) {
            $user = Utilisateur::firstOrCreate(
                ['email' => "clienttest$i@example.com"],
                [
                    'nom' => "ClientTest$i",
                    'prenom' => "Prenom$i",
                    'mot_de_passe' => Hash::make('password123'),
                    'role' => 'client',
                ]
            );
            
            $client = Client::firstOrCreate([
                'utilisateur_id' => $user->id,
            ]);
            
            $clients[] = $client;
        }

        // 3. Create Demandes (Projects) and Propositions
        $descriptions = [
            "Développement d'une application de gestion de stock",
            "Création d'un site vitrine pour une boulangerie",
            "Refonte du design de l'application mobile",
            "Intégration d'une API de paiement",
            "Création d'un logo et d'une charte graphique"
        ];

        foreach ($descriptions as $index => $desc) {
            $client = $clients[$index % count($clients)];
            
            $demande = Demande::create([
                'client_id' => $client->id,
                'description' => $desc,
                'date_publication' => now()->subDays(rand(5, 30)),
                'deadline' => now()->addDays(rand(10, 60)),
                'budget' => rand(20000, 150000),
                'statut' => 'ouverte',
            ]);

            // Create a proposition for Ahmed Zitouni
            // We'll set some to "accepted"
            $isAccepted = ($index % 2 == 0); // half of them accepted
            
            if ($isAccepted) {
                $demande->update(['statut' => 'fermee']); // so he can evaluate them! Or 'en_cours'
            }

            Proposition::create([
                'freelancer_id' => $freelancer->id,
                'demande_id' => $demande->id,
                'date_proposition' => now()->subDays(rand(1, 10)),
                'accepted' => $isAccepted,
            ]);
        }
        
        echo "Database populated successfully for freelancer ID 1!\n";
    }
}
