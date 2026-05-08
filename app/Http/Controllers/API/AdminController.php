<?php

namespace App\Http\Controllers\API;

use App\Http\Controllers\Controller;
use App\Models\Utilisateur;
use App\Models\Demande;
use App\Models\Freelancer;
use App\Models\Abonnement;
use Illuminate\Http\Request;

class AdminController extends Controller
{
    // Middleware check — only admins can access these
    private function checkAdmin(Request $request)
    {
        if ($request->user()->role !== 'admin') {
            return response()->json(['message' => 'Accès refusé: admins uniquement'], 403);
        }
        return null;
    }

    // GET /api/admin/utilisateurs --- list all users
    public function gererUtilisateurs(Request $request)
    {
        $denied = $this->checkAdmin($request);
        if ($denied) return $denied;

        $utilisateurs = Utilisateur::with(['client', 'freelancer'])
            ->orderBy('created_at', 'desc')
            ->paginate(20);

        return response()->json($utilisateurs);
    }

    // PUT /api/admin/utilisateurs/{id}/valider --- validate a user identity
    public function validerIdentite(Request $request, $id)
    {
        $denied = $this->checkAdmin($request);
        if ($denied) return $denied;

        $utilisateur = Utilisateur::findOrFail($id);

        // You can extend this later with an 'identite_validee' boolean field
        return response()->json([
            'success'     => true,
            'message'     => "Identité de {$utilisateur->nom} validée",
            'utilisateur' => $utilisateur,
        ]);
    }

    // GET /api/admin/statistiques --- platform overview stats
    public function consulterStatistiques(Request $request)
    {
        $denied = $this->checkAdmin($request);
        if ($denied) return $denied;

        $stats = [
            'total_utilisateurs' => Utilisateur::count(),
            'total_clients'      => Utilisateur::where('role', 'client')->count(),
            'total_freelancers'  => Utilisateur::where('role', 'freelancer')->count(),
            'total_demandes'     => Demande::count(),
            'demandes_ouvertes'  => Demande::where('statut', 'ouverte')->count(),
            'demandes_en_cours'  => Demande::where('statut', 'en_cours')->count(),
            'demandes_fermees'   => Demande::where('statut', 'fermee')->count(),
            'top_freelancers'    => Freelancer::with('utilisateur')
                                        ->orderBy('note_moyenne', 'desc')
                                        ->take(5)
                                        ->get(),
            'abonnements_actifs' => Abonnement::where('actif', true)->count(),
            'revenus_total'      => Abonnement::where('statut_paiement', 'confirme')->sum('prix'),
        ];

        return response()->json([
            'success' => true,
            'stats'   => $stats,
        ]);
    }
}