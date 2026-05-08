<?php

namespace App\Http\Controllers\API;

use App\Http\Controllers\Controller;
use App\Models\Utilisateur;
use App\Models\Client;
use App\Models\Freelancer;
use App\Models\Administrateur;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Hash;

class AuthController extends Controller
{
    public function register(Request $request)
    {
        $request->validate([
            'nom'          => 'required|string|max:255',
            'prenom'       => 'nullable|string|max:255',
            'email'        => 'required|email|unique:utilisateurs,email',
            'mot_de_passe' => 'required|string|min:6',
            'num_tel'      => 'nullable|string',
            'adresse'      => 'nullable|string',
            'role'         => 'required|in:client,freelancer',
        ]);

        $user = Utilisateur::create([
            'nom'              => $request->nom,
            'prenom'           => $request->prenom,
            'email'            => $request->email,
            'mot_de_passe'     => Hash::make($request->mot_de_passe),
            'num_tel'          => $request->num_tel,
            'adresse'          => $request->adresse,
            'role'             => $request->role,
            'date_inscription' => now(),
        ]);

        if ($request->role === 'client') {
            Client::create(['utilisateur_id' => $user->id]);
        } elseif ($request->role === 'freelancer') {
            Freelancer::create([
                'utilisateur_id' => $user->id,
                'note_moyenne'   => 0,
            ]);
        }

        $token = $user->createToken('freework_token')->plainTextToken;

        return response()->json([
            'success' => true,
            'message' => 'Compte créé avec succès',
            'token'   => $token,
            'user'    => $user->load('client', 'freelancer'),
        ], 201);
    }

    public function login(Request $request)
    {
        $request->validate([
            'email'        => 'required|email',
            'mot_de_passe' => 'required|string',
        ]);

        $user = Utilisateur::where('email', $request->email)->first();

        if (!$user || !Hash::check($request->mot_de_passe, $user->mot_de_passe)) {
            return response()->json([
                'success' => false,
                'message' => 'Email ou mot de passe incorrect',
            ], 401);
        }

        $user->tokens()->delete();
        $token = $user->createToken('freework_token')->plainTextToken;

        return response()->json([
            'success' => true,
            'token'   => $token,
            'user'    => $user->load('client', 'freelancer'),
        ]);
    }

    public function logout(Request $request)
    {
        $request->user()->currentAccessToken()->delete();

        return response()->json([
            'success' => true,
            'message' => 'Déconnecté avec succès',
        ]);
    }

    public function me(Request $request)
    {
        return response()->json([
            'success' => true,
            'user'    => $request->user()->load('client', 'freelancer'),
        ]);
    }
}