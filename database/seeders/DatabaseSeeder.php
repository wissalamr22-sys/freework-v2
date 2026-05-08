<?php

namespace Database\Seeders;

use App\Models\Client;
use App\Models\Demande;
use App\Models\Evaluation;
use App\Models\Freelancer;
use App\Models\Specialite;
use App\Models\Utilisateur;
use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\Hash;
use Illuminate\Support\Str;

class DatabaseSeeder extends Seeder
{
    /**
     * Seed the application's database.
     */
    public function run(): void
    {
        // 1. CRÉATION DES SPÉCIALITÉS
        $specialites = [
            Specialite::create(['nom' => 'Développement Web']),
            Specialite::create(['nom' => 'Design Graphique']),
            Specialite::create(['nom' => 'Marketing Digital']),
            Specialite::create(['nom' => 'Rédaction']),
            Specialite::create(['nom' => 'Traduction']),
        ];

        // 2. CRÉATION DE 3 CLIENTS (Faux profils)
        $clients = [];
        $clientsData = [
            ['nom' => 'Benali', 'prenom' => 'Karim', 'email' => 'client1@freework.dz'],
            ['nom' => 'Mahdi', 'prenom' => 'Sarah', 'email' => 'client2@freework.dz'],
            ['nom' => 'Kaddour', 'prenom' => 'Amine', 'email' => 'client3@freework.dz'],
        ];

        foreach ($clientsData as $data) {
            $user = Utilisateur::create([
                'nom' => $data['nom'],
                'prenom' => $data['prenom'],
                'email' => $data['email'],
                'mot_de_passe' => Hash::make('password123'),
                'role' => 'client',
                'date_inscription' => now(),
            ]);

            $clients[] = Client::create([
                'utilisateur_id' => $user->id,
            ]);
        }

        // 3. CRÉATION DE 5 FREELANCERS
        $freelancers = [];
        $freelancersData = [
            ['nom' => 'Zitouni', 'prenom' => 'Ahmed', 'email' => 'dev@freework.dz', 'bio' => 'Développeur Fullstack expérimenté en Laravel et React.'],
            ['nom' => 'Saidi', 'prenom' => 'Lydia', 'email' => 'design@freework.dz', 'bio' => 'Graphiste créative passionnée par l\'UI/UX Design.'],
            ['nom' => 'Brahimi', 'prenom' => 'Youssef', 'email' => 'marketing@freework.dz', 'bio' => 'Expert SEO et Facebook Ads.'],
            ['nom' => 'Toumi', 'prenom' => 'Rania', 'email' => 'redac@freework.dz', 'bio' => 'Rédactrice web freelance pour blogs et e-commerce.'],
            ['nom' => 'Mansouri', 'prenom' => 'Omar', 'email' => 'trad@freework.dz', 'bio' => 'Traducteur trilingue certifié.'],
        ];

        foreach ($freelancersData as $i => $data) {
            $user = Utilisateur::create([
                'nom' => $data['nom'],
                'prenom' => $data['prenom'],
                'email' => $data['email'],
                'mot_de_passe' => Hash::make('password123'),
                'role' => 'freelancer',
                'date_inscription' => now(),
            ]);

            $freelancer = Freelancer::create([
                'utilisateur_id' => $user->id,
                'bio' => $data['bio'],
                'portfolio' => 'https://portfolio-' . $i . '.dz',
                'note_moyenne' => rand(3, 5) + (rand(0, 9) / 10), // Ex: 4.5
            ]);

            // Assigner une ou deux spécialités au hasard
            $freelancer->specialites()->attach([
                $specialites[rand(0, 4)]->id,
            ]);

            $freelancers[] = $freelancer;
        }

        // 4. CRÉATION DE 5 DEMANDES (Projets)
        $demandes = [];
        $demandesData = [
            ['desc' => 'J\'ai besoin d\'un site vitrine pour mon restaurant à Alger. Budget flexible.', 'budget' => 50000],
            ['desc' => 'Recherche graphiste pour créer le logo de ma nouvelle startup e-commerce.', 'budget' => 15000],
            ['desc' => 'Besoin d\'un community manager pour gérer ma page Instagram pendant 1 mois.', 'budget' => 20000],
            ['desc' => 'Traduction d\'un document juridique de 10 pages du français vers l\'arabe.', 'budget' => 8000],
            ['desc' => 'Création d\'une application mobile Flutter de livraison.', 'budget' => 120000],
        ];

        foreach ($demandesData as $data) {
            $demandes[] = Demande::create([
                'client_id' => $clients[rand(0, 2)]->id,
                'description' => $data['desc'],
                'date_publication' => now()->subDays(rand(1, 10)),
                'deadline' => now()->addDays(rand(5, 30)),
                'budget' => $data['budget'],
                'statut' => 'ouverte',
            ]);
        }

        // 5. CRÉATION DE QUELQUES ÉVALUATIONS (Avis clients)
        for ($i = 0; $i < 8; $i++) {
            $freelancer = $freelancers[rand(0, 4)];
            Evaluation::create([
                'client_id' => $clients[rand(0, 2)]->id,
                'freelancer_id' => $freelancer->id,
                'note' => rand(4, 5),
                'commentaire' => 'Excellent travail, très professionnel et livraison dans les temps. Je recommande fortement !',
                'date_evaluation' => now()->subDays(rand(1, 30)),
            ]);
            
            // Mettre à jour la note moyenne du freelancer
            $newAvg = Evaluation::where('freelancer_id', $freelancer->id)->avg('note');
            $freelancer->update(['note_moyenne' => round($newAvg, 2)]);
        }

        // Message de succès
        $this->command->info('✅ La base de données a été remplie avec succès avec des données algériennes fictives !');
        $this->command->info('----------------------------------------------------');
        $this->command->info('Voici quelques comptes pour vous connecter :');
        $this->command->info('👤 Client : client1@freework.dz / Mdp: password123');
        $this->command->info('💻 Freelancer : dev@freework.dz / Mdp: password123');
    }
}
