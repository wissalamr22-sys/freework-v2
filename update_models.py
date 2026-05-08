#!/usr/bin/env python3
"""
FreeWork DZ - Model File Updater
Updates all model files to match your DOCX exactly
Creates backups of all files before updating
"""

import os
import shutil
from datetime import datetime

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
# MODEL CONTENTS - EXACTLY FROM YOUR DOCX FILE
# ============================================================================

MODEL_CONTENTS = {
    'Client': '''<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Client extends Model
{
    protected $table = 'clients';
    
    protected $fillable = [
        'utilisateur_id', 'prenom', 'num_tel', 'adresse',
    ];

    public function utilisateur()
    {
        return $this->belongsTo(Utilisateur::class, 'utilisateur_id');
    }

    public function demandes()
    {
        return $this->hasMany(Demande::class, 'client_id');
    }

    public function abonnements()
    {
        return $this->hasMany(AbonnementClient::class, 'client_id');
    }

    public function evaluations()
    {
        return $this->hasMany(Evaluation::class, 'client_id');
    }
}''',

    'Freelancer': '''<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Freelancer extends Model
{
    protected $table = 'freelancers';
    
    protected $fillable = [
        'utilisateur_id', 'portfolio', 'note_moyenne', 'photo_profil', 'bio',
    ];

    public function utilisateur()
    {
        return $this->belongsTo(Utilisateur::class, 'utilisateur_id');
    }

    public function specialites()
    {
        return $this->belongsToMany(
            Specialite::class,
            'freelancer_specialites',
            'freelancer_id',
            'specialite_id'
        );
    }

    public function propositions()
    {
        return $this->hasMany(Proposition::class, 'freelancer_id');
    }

    public function abonnements()
    {
        return $this->hasMany(AbonnementFreelancer::class, 'freelancer_id');
    }

    public function evaluations()
    {
        return $this->hasMany(Evaluation::class, 'freelancer_id');
    }
}''',

    'Administrateur': '''<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Administrateur extends Model
{
    protected $table = 'administrateurs';
    
    protected $fillable = [
        'utilisateur_id', 'fonction',
    ];

    public function utilisateur()
    {
        return $this->belongsTo(Utilisateur::class, 'utilisateur_id');
    }
}''',

    'Specialite': '''<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Specialite extends Model
{
    protected $table = 'specialites';
    
    protected $fillable = [
        'nom_specialite', 'description',
    ];

    public function freelancers()
    {
        return $this->belongsToMany(
            Freelancer::class,
            'freelancer_specialites',
            'specialite_id',
            'freelancer_id'
        );
    }
}''',

    'FreelancerSpecialite': '''<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class FreelancerSpecialite extends Model
{
    protected $table = 'freelancer_specialites';
    
    protected $fillable = [
        'freelancer_id', 'specialite_id',
    ];

    public function freelancer()
    {
        return $this->belongsTo(Freelancer::class);
    }

    public function specialite()
    {
        return $this->belongsTo(Specialite::class);
    }
}''',

    'Demande': '''<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Demande extends Model
{
    protected $table = 'demandes';
    
    protected $fillable = [
        'client_id', 'description', 'date_publication',
        'deadline', 'budget', 'date_expiration', 'statut',
    ];

    protected $casts = [
        'date_publication' => 'date',
        'deadline' => 'date',
        'date_expiration' => 'date',
    ];

    public function client()
    {
        return $this->belongsTo(Client::class, 'client_id');
    }

    public function propositions()
    {
        return $this->hasMany(Proposition::class, 'demande_id');
    }
}''',

    'Service': '''<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Service extends Model
{
    protected $table = 'services';
    
    protected $fillable = [
        'nom_service', 'description',
    ];
}''',

    'Proposition': '''<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Proposition extends Model
{
    protected $table = 'propositions';
    
    protected $fillable = [
        'freelancer_id', 'demande_id', 'date_proposition',
        'accepted', 'message', 'prix_propose',
    ];

    protected $casts = [
        'date_proposition' => 'date',
        'accepted' => 'boolean',
    ];

    public function freelancer()
    {
        return $this->belongsTo(Freelancer::class, 'freelancer_id');
    }

    public function demande()
    {
        return $this->belongsTo(Demande::class, 'demande_id');
    }
}''',

    'AbonnementFreelancer': '''<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class AbonnementFreelancer extends Model
{
    protected $table = 'abonnements_freelancer';
    
    protected $fillable = [
        'freelancer_id', 'date_debut', 'date_fin',
        'type_abonnement', 'prix', 'actif',
    ];

    protected $casts = [
        'date_debut' => 'date',
        'date_fin' => 'date',
        'actif' => 'boolean',
    ];

    public function freelancer()
    {
        return $this->belongsTo(Freelancer::class, 'freelancer_id');
    }
}''',

    'AbonnementClient': '''<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class AbonnementClient extends Model
{
    protected $table = 'abonnements_client';
    
    protected $fillable = [
        'client_id', 'date_debut', 'date_fin',
        'type_abonnement', 'prix', 'actif',
    ];

    protected $casts = [
        'date_debut' => 'date',
        'date_fin' => 'date',
        'actif' => 'boolean',
    ];

    public function client()
    {
        return $this->belongsTo(Client::class, 'client_id');
    }
}''',

    'Evaluation': '''<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Evaluation extends Model
{
    protected $table = 'evaluations';
    
    protected $fillable = [
        'client_id', 'freelancer_id', 'note', 'commentaire', 'date_evaluation',
    ];

    protected $casts = [
        'date_evaluation' => 'date',
    ];

    public function client()
    {
        return $this->belongsTo(Client::class, 'client_id');
    }

    public function freelancer()
    {
        return $this->belongsTo(Freelancer::class, 'freelancer_id');
    }
}'''
}

def create_backup(file_path):
    """Create a backup of the file with .backup extension"""
    backup_path = file_path + '.backup'
    try:
        shutil.copy2(file_path, backup_path)
        return True
    except Exception as e:
        print_error(f"Failed to create backup for {file_path}: {str(e)}")
        return False

def update_model_files():
    """Update all model files with correct content"""
    
    models_path = r'C:\xampp\htdocs\freework-backend\app\Models'
    
    if not os.path.exists(models_path):
        print_error(f"Models path not found: {models_path}")
        return
    
    print_header("UPDATING MODEL FILES")
    print_info(f"Looking for files in: {models_path}")
    
    # Files to update (excluding Utilisateur which is already correct)
    files_to_update = {
        'Client.php': 'Client',
        'Freelancer.php': 'Freelancer',
        'Administrateur.php': 'Administrateur',
        'Specialite.php': 'Specialite',
        'FreelancerSpecialite.php': 'FreelancerSpecialite',
        'Demande.php': 'Demande',
        'Service.php': 'Service',
        'Proposition.php': 'Proposition',
        'AbonnementFreelancer.php': 'AbonnementFreelancer',
        'AbonnementClient.php': 'AbonnementClient',
        'Evaluation.php': 'Evaluation'
    }
    
    updated_count = 0
    skipped_count = 0
    error_count = 0
    
    for filename, model_key in files_to_update.items():
        file_path = os.path.join(models_path, filename)
        
        if os.path.exists(file_path):
            try:
                # Create backup first
                if create_backup(file_path):
                    # Write new content
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(MODEL_CONTENTS[model_key])
                    
                    print_success(f"Updated: {filename}")
                    print_info(f"  → Backup created: {filename}.backup")
                    updated_count += 1
                else:
                    error_count += 1
                
            except Exception as e:
                print_error(f"Failed to update {filename}: {str(e)}")
                error_count += 1
        else:
            print_warning(f"File not found: {filename}")
            skipped_count += 1
    
    # Check for Utilisateur.php (already correct)
    utilisateur_path = os.path.join(models_path, 'Utilisateur.php')
    if os.path.exists(utilisateur_path):
        print_info("\nUtilisateur.php is already correct (skipped)")
    
    print_header("SUMMARY")
    print_success(f"Files updated: {updated_count}")
    print_info(f"Files skipped (not found): {skipped_count}")
    if error_count > 0:
        print_error(f"Errors: {error_count}")
    else:
        print_success("All files updated successfully!")

def main():
    """Main function"""
    print_header("FreeWork DZ - Model File Updater")
    print_info("This script will update ALL your model files to match your DOCX")
    print_info("The following files will be updated:")
    for filename in ['Client.php', 'Freelancer.php', 'Administrateur.php', 
                    'Specialite.php', 'FreelancerSpecialite.php', 'Demande.php',
                    'Service.php', 'Proposition.php', 'AbonnementFreelancer.php',
                    'AbonnementClient.php', 'Evaluation.php']:
        print_info(f"  → {filename}")
    print_warning("\n⚠️  BACKUPS WILL BE CREATED for all files (filename.php.backup)")
    print_info("Utilisateur.php is already correct and will be skipped")
    
    response = input(f"\n{Colors.BOLD}Do you want to continue? (yes/no): {Colors.END}")
    
    if response.lower() in ['yes', 'y']:
        update_model_files()
        print_success("\n✨ Model files updated successfully!")
        print_info("\nNext steps:")
        print_info("1. Review the changes (check the .backup files for original content)")
        print_info("2. If everything looks good, you can delete the .backup files")
        print_info("3. Continue with Step 11 from your guide")
    else:
        print_info("Operation cancelled.")

if __name__ == "__main__":
    main()