#!/usr/bin/env python3
"""
FreeWork DZ - Controller File Creator (FIXED VERSION)
Creates all API controller files with the exact code from your DOCX
"""

import os
import shutil

# Colors for terminal output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_success(msg):
    print(f"{Colors.GREEN}✓ {msg}{Colors.END}")

def print_error(msg):
    print(f"{Colors.FAIL}✗ {msg}{Colors.END}")

def print_info(msg):
    print(f"{Colors.BLUE}ℹ {msg}{Colors.END}")

def print_warning(msg):
    print(f"{Colors.WARNING}⚠ {msg}{Colors.END}")

def print_header(msg):
    print(f"\n{Colors.BOLD}{Colors.HEADER}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.HEADER}  {msg}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.HEADER}{'='*60}{Colors.END}\n")

# ============================================================================
# CONTROLLER CONTENTS - EXACTLY FROM YOUR DOCX FILE
# Using raw strings (r''') to avoid escape character issues
# ============================================================================

CONTROLLER_CONTENTS = {
    'AuthController': r'''<?php

namespace App\Http\Controllers\API;

use App\Http\Controllers\Controller;
use App\Models\Utilisateur;
use App\Models\Client;
use App\Models\Freelancer;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Hash;

class AuthController extends Controller
{
    // REGISTER
    public function register(Request $request)
    {
        // 1. Validate the incoming data
        $validated = $request->validate([
            'nom' => 'required|string|max:255',
            'email' => 'required|email|unique:utilisateurs,email',
            'mot_de_passe' => 'required|string|min:6',
            'role' => 'required|in:client,freelancer',
            // Client-specific fields (optional at registration)
            'prenom' => 'nullable|string',
            'num_tel' => 'nullable|string',
            'adresse' => 'nullable|string',
        ]);

        // 2. Create the base user
        $user = Utilisateur::create([
            'nom' => $request->nom,
            'email' => $request->email,
            'mot_de_passe' => Hash::make($request->mot_de_passe),
            'role' => $request->role,
            'date_inscription' => now(),
        ]);

        // 3. Create the role-specific profile record
        if ($request->role === 'client') {
            Client::create([
                'utilisateur_id' => $user->id,
                'prenom' => $request->prenom,
                'num_tel' => $request->num_tel,
                'adresse' => $request->adresse,
            ]);
        } elseif ($request->role === 'freelancer') {
            Freelancer::create([
                'utilisateur_id' => $user->id,
                'note_moyenne' => 0,
            ]);
        }

        // 4. Create and return the Sanctum token
        $token = $user->createToken('freework_token')->plainTextToken;

        return response()->json([
            'success' => true,
            'message' => 'Compte créé avec succès',
            'token' => $token,
            'user' => $user->load('client', 'freelancer'),
        ], 201);
    }

    // LOGIN
    public function login(Request $request)
    {
        $request->validate([
            'email' => 'required|email',
            'mot_de_passe' => 'required|string',
        ]);

        // Find the user by email
        $user = Utilisateur::where('email', $request->email)->first();

        // Check user exists AND password matches
        if (!$user || !Hash::check($request->mot_de_passe, $user->mot_de_passe)) {
            return response()->json([
                'success' => false,
                'message' => 'Email ou mot de passe incorrect',
            ], 401);
        }

        // Delete old tokens (enforces single-device login)
        $user->tokens()->delete();

        // Issue new token
        $token = $user->createToken('freework_token')->plainTextToken;

        return response()->json([
            'success' => true,
            'token' => $token,
            'user' => $user->load('client', 'freelancer'),
        ]);
    }

    // LOGOUT
    public function logout(Request $request)
    {
        // Delete only the current device's token
        $request->user()->currentAccessToken()->delete();

        return response()->json([
            'success' => true,
            'message' => 'Déconnecté avec succès',
        ]);
    }

    // GET CURRENT USER
    public function me(Request $request)
    {
        return response()->json([
            'success' => true,
            'user' => $request->user()->load('client', 'freelancer'),
        ]);
    }
}''',

    'DemandeController': r'''<?php

namespace App\Http\Controllers\API;

use App\Http\Controllers\Controller;
use App\Models\Demande;
use Illuminate\Http\Request;

class DemandeController extends Controller
{
    // GET /api/demandes --- list all open demandes (freelancers browse here)
    public function index()
    {
        $demandes = Demande::with('client.utilisateur')
            ->where('statut', 'ouverte')
            ->latest()
            ->paginate(15);

        return response()->json($demandes);
    }

    // POST /api/demandes --- client creates a new job posting
    public function store(Request $request)
    {
        $request->validate([
            'description' => 'required|string|min:20',
            'budget' => 'nullable|numeric|min:0',
            'deadline' => 'nullable|date|after:today',
            'date_expiration' => 'nullable|date|after:today',
        ]);

        // Only clients can create demandes
        $client = $request->user()->client;

        if (!$client) {
            return response()->json(['message' => 'Accès refusé: clients uniquement'], 403);
        }

        $demande = Demande::create([
            'client_id' => $client->id,
            'description' => $request->description,
            'date_publication' => now()->toDateString(),
            'budget' => $request->budget,
            'deadline' => $request->deadline,
            'date_expiration' => $request->date_expiration,
            'statut' => 'ouverte',
        ]);

        return response()->json([
            'success' => true,
            'demande' => $demande->load('client.utilisateur'),
        ], 201);
    }

    // GET /api/demandes/{id} --- get one demande with all its propositions
    public function show($id)
    {
        $demande = Demande::with([
            'client.utilisateur',
            'propositions.freelancer.utilisateur',
        ])->findOrFail($id);

        return response()->json($demande);
    }

    // PUT /api/demandes/{id} --- update a demande
    public function update(Request $request, $id)
    {
        $demande = Demande::findOrFail($id);
        
        $demande->update($request->only([
            'description', 'budget', 'deadline', 'statut',
        ]));

        return response()->json(['success' => true, 'demande' => $demande]);
    }

    // DELETE /api/demandes/{id}
    public function destroy($id)
    {
        Demande::findOrFail($id)->delete();

        return response()->json(['message' => 'Demande supprimée']);
    }
}''',

    'PropositionController': r'''<?php

namespace App\Http\Controllers\API;

use App\Http\Controllers\Controller;
use App\Models\Proposition;
use App\Models\Demande;
use Illuminate\Http\Request;

class PropositionController extends Controller
{
    // POST /api/propositions --- freelancer applies to a job
    public function store(Request $request)
    {
        $request->validate([
            'demande_id' => 'required|exists:demandes,id',
            'message' => 'nullable|string',
            'prix_propose' => 'nullable|numeric|min:0',
        ]);

        $freelancer = $request->user()->freelancer;

        if (!$freelancer) {
            return response()->json(['message' => 'Accès refusé: freelancers uniquement'], 403);
        }

        // Prevent double-applying
        $alreadyApplied = Proposition::where('freelancer_id', $freelancer->id)
            ->where('demande_id', $request->demande_id)
            ->exists();

        if ($alreadyApplied) {
            return response()->json(['message' => 'Vous avez déjà postulé'], 422);
        }

        $proposition = Proposition::create([
            'freelancer_id' => $freelancer->id,
            'demande_id' => $request->demande_id,
            'date_proposition' => now()->toDateString(),
            'message' => $request->message,
            'prix_propose' => $request->prix_propose,
            'accepted' => false,
        ]);

        return response()->json([
            'success' => true,
            'proposition' => $proposition->load('freelancer.utilisateur'),
        ], 201);
    }

    // POST /api/propositions/{id}/accept --- client accepts a freelancer
    public function accept(Request $request, $id)
    {
        $proposition = Proposition::with('demande')->findOrFail($id);
        
        // Mark this proposition as accepted
        $proposition->update(['accepted' => true]);
        
        // Mark the demande as in-progress and close it to new proposals
        $proposition->demande->update(['statut' => 'en_cours']);

        return response()->json([
            'success' => true,
            'proposition' => $proposition,
        ]);
    }

    // GET /api/propositions/my --- freelancer sees their own applications
    public function myPropositions(Request $request)
    {
        $freelancer = $request->user()->freelancer;
        
        $propositions = Proposition::with('demande.client.utilisateur')
            ->where('freelancer_id', $freelancer->id)
            ->latest()
            ->get();

        return response()->json($propositions);
    }
}''',

    'FreelancerController': r'''<?php

namespace App\Http\Controllers\API;

use App\Http\Controllers\Controller;
use App\Models\Freelancer;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Storage;

class FreelancerController extends Controller
{
    // GET /api/freelancers --- list all freelancers
    public function index()
    {
        $freelancers = Freelancer::with(['utilisateur', 'specialites'])
            ->orderBy('note_moyenne', 'desc')
            ->paginate(20);

        return response()->json($freelancers);
    }

    // GET /api/freelancers/{id} --- get one freelancer profile
    public function show($id)
    {
        $freelancer = Freelancer::with([
            'utilisateur',
            'specialites',
            'evaluations.client.utilisateur',
        ])->findOrFail($id);

        // Add the full photo URL to the response
        if ($freelancer->photo_profil) {
            $freelancer->photo_url = asset('storage/' . $freelancer->photo_profil);
        }

        return response()->json($freelancer);
    }

    // POST /api/freelancers/photo --- upload profile photo
    public function uploadPhoto(Request $request)
    {
        $request->validate([
            'photo' => 'required|image|mimes:jpeg,png,jpg|max:2048',
        ]);

        $freelancer = $request->user()->freelancer;

        if (!$freelancer) {
            return response()->json(['message' => 'Profil freelancer introuvable'], 404);
        }

        // Step 1: Delete the old photo to save disk space
        if ($freelancer->photo_profil) {
            Storage::disk('public')->delete($freelancer->photo_profil);
        }

        // Step 2: Store the new file
        $path = $request->file('photo')->store('photos/freelancers', 'public');
        
        // Step 3: Save the path in the database
        $freelancer->update(['photo_profil' => $path]);

        // Step 4: Return the full accessible URL to Flutter
        return response()->json([
            'success' => true,
            'photo_url' => asset('storage/' . $path),
        ]);
    }

    // PUT /api/freelancers/profile --- update profile info
    public function updateProfile(Request $request)
    {
        $freelancer = $request->user()->freelancer;

        if (!$freelancer) {
            return response()->json(['message' => 'Profil freelancer introuvable'], 404);
        }

        $freelancer->update($request->only(['portfolio', 'bio']));
        
        // Update base user info too
        $request->user()->update($request->only(['nom']));

        return response()->json([
            'success' => true,
            'freelancer' => $freelancer->load('utilisateur', 'specialites'),
        ]);
    }

    // POST /api/freelancers/specialites --- add specialities to profile
    public function addSpecialites(Request $request)
    {
        $request->validate([
            'specialite_ids' => 'required|array',
            'specialite_ids.*' => 'exists:specialites,id',
        ]);

        $freelancer = $request->user()->freelancer;
        
        // sync() replaces all specialities with the new list
        $freelancer->specialites()->sync($request->specialite_ids);

        return response()->json([
            'success' => true,
            'specialites' => $freelancer->specialites,
        ]);
    }
}''',

    'EvaluationController': r'''<?php

namespace App\Http\Controllers\API;

use App\Http\Controllers\Controller;
use App\Models\Evaluation;
use App\Models\Freelancer;
use Illuminate\Http\Request;

class EvaluationController extends Controller
{
    // POST /api/evaluations --- client rates a freelancer
    public function store(Request $request)
    {
        $request->validate([
            'freelancer_id' => 'required|exists:freelancers,id',
            'note' => 'required|integer|min:1|max:5',
            'commentaire' => 'nullable|string',
        ]);

        $client = $request->user()->client;

        if (!$client) {
            return response()->json(['message' => 'Seuls les clients peuvent évaluer'], 403);
        }

        $evaluation = Evaluation::create([
            'client_id' => $client->id,
            'freelancer_id' => $request->freelancer_id,
            'note' => $request->note,
            'commentaire' => $request->commentaire,
            'date_evaluation' => now()->toDateString(),
        ]);

        // Recalculate the freelancer's average rating automatically
        $freelancer = Freelancer::find($request->freelancer_id);
        $newAverage = Evaluation::where('freelancer_id', $request->freelancer_id)
            ->avg('note');
        $freelancer->update(['note_moyenne' => round($newAverage, 2)]);

        return response()->json(['success' => true, 'evaluation' => $evaluation], 201);
    }

    // GET /api/evaluations/freelancer/{id} --- get all ratings for a freelancer
    public function freelancerEvaluations($freelancerId)
    {
        $evaluations = Evaluation::with('client.utilisateur')
            ->where('freelancer_id', $freelancerId)
            ->latest()
            ->get();

        return response()->json($evaluations);
    }
}''',

    'AbonnementController': r'''<?php

namespace App\Http\Controllers\API;

use App\Http\Controllers\Controller;
use Illuminate\Http\Request;

class AbonnementController extends Controller
{
    // GET /api/abonnements
    public function index()
    {
        // This is a placeholder - implement according to your needs
        return response()->json(['message' => 'Abonnements endpoint']);
    }

    // POST /api/abonnements
    public function store(Request $request)
    {
        // This is a placeholder - implement according to your needs
        return response()->json(['message' => 'Store abonnement endpoint']);
    }
}'''
}

def create_controllers():
    """Create all controller files with the correct content"""
    
    controllers_path = r'C:\xampp\htdocs\freework-backend\app\Http\Controllers\API'
    
    # Create the directory if it doesn't exist
    if not os.path.exists(controllers_path):
        os.makedirs(controllers_path)
        print_info(f"Created directory: {controllers_path}")
    
    print_header("CREATING CONTROLLER FILES")
    print_info(f"Creating files in: {controllers_path}")
    
    created_count = 0
    skipped_count = 0
    error_count = 0
    
    # Create each controller
    for controller_name, content in CONTROLLER_CONTENTS.items():
        file_path = os.path.join(controllers_path, f"{controller_name}.php")
        
        # Check if file already exists
        if os.path.exists(file_path):
            # Create backup of existing file
            backup_path = file_path + '.backup'
            shutil.copy2(file_path, backup_path)
            print_warning(f"File already exists: {controller_name}.php")
            print_info(f"  → Backup created: {controller_name}.php.backup")
        
        try:
            # Write the file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            if os.path.exists(file_path):
                print_success(f"Created/Updated: {controller_name}.php")
                created_count += 1
            else:
                error_count += 1
                
        except Exception as e:
            print_error(f"Failed to create {controller_name}.php: {str(e)}")
            error_count += 1
    
    print_header("SUMMARY")
    print_success(f"Controllers created/updated: {created_count}")
    if skipped_count > 0:
        print_info(f"Skipped: {skipped_count}")
    if error_count > 0:
        print_error(f"Errors: {error_count}")
    else:
        print_success("All controllers created successfully!")

def main():
    """Main function"""
    print_header("FreeWork DZ - Controller File Creator (FIXED VERSION)")
    print_info("This script will create ALL your API controller files")
    print_info("The following controllers will be created:")
    for controller in CONTROLLER_CONTENTS.keys():
        print_info(f"  → {controller}.php")
    print_warning("\n⚠️  If files already exist, backups will be created with .backup extension")
    
    response = input(f"\n{Colors.BOLD}Do you want to continue? (yes/no): {Colors.END}")
    
    if response.lower() in ['yes', 'y']:
        create_controllers()
        print_success("\n✨ Controller files created successfully!")
        print_info("\nNext steps:")
        print_info("1. Review the created files in app/Http/Controllers/API/")
        print_info("2. If any files had backups, you can compare changes")
        print_info("3. Continue with Step 11 (File Uploads) from your guide")
    else:
        print_info("Operation cancelled.")

if __name__ == "__main__":
    main()