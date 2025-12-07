# Placeholder for ai_config.py
"""
AI Configuration module for DevSecOps pipeline.
This module provides functionality to load and manage AI configuration settings.
"""
import os
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class AIConfig:
    """
    A configuration manager for AI settings in the DevSecOps pipeline.
    """
    
    DEFAULT_CONFIG = {
        "anthropic": {
            "api_key_env": "ANTHROPIC_API_KEY",
            "model": "claude-3-opus-20240229",
            "max_tokens": 4096,
            "temperature": 0.7
        },
        "gemini": {
            "api_key_env": "GEMINI_API_KEY",
            "model": "gemini-1.5-pro-latest",
            "max_tokens": 4096,
            "temperature": 0.7
        },
        "default_provider": "anthropic",
        "thresholds": {
            "jacoco": {
                "line_coverage": 0.8,
                "branch_coverage": 0.7
            },
            "sonarqube": {
                "critical_threshold": 0,
                "high_threshold": 5
            },
            "dependency_check": {
                "critical_threshold": 0,
                "high_threshold": 3
            },
            "trivy": {
                "critical_threshold": 0,
                "high_threshold": 5
            },
            "zap": {
                "critical_threshold": 0,
                "high_threshold": 3
            }
        },
        "features": {
            "generate_tests": True,
            "generate_code_fixes": True,
            "generate_dependency_fixes": True,
            "generate_docker_fixes": True,
            "send_email_reports": True
        },
        "email": {
            "sender": "ai-devsecops@example.com",
            "recipients": ["devteam@example.com"],
            "security_recipients": ["securityteam@example.com"],
            "smtp_server": "smtp.example.com",
            "smtp_port": 587,
            "smtp_username_env": "SMTP_USERNAME",
            "smtp_password_env": "SMTP_PASSWORD"
        }
    }
    
    def __init__(self, config_path=None):
        """
        Initialize the AIConfig with a configuration file path.
        
        Args:
            config_path: Path to the configuration JSON file. If None, uses default.
        """
        self.config = self.DEFAULT_CONFIG.copy()
        
        if config_path is None:
            # Default to the config file in resources/config
            root_dir = Path(__file__).parent.parent.parent.parent
            config_path = os.path.join(root_dir, "resources", "config", "ai-config.json")
        
        self.config_path = config_path
        self.load_config()
    
    def load_config(self):
        """
        Load configuration from the JSON file.
        
        Returns:
            bool: True if configuration was loaded successfully, False otherwise
        """
        if not os.path.exists(self.config_path):
            logger.warning(f"Configuration file {self.config_path} not found. Using default configuration.")
            return False
        
        try:
            with open(self.config_path, 'r') as file:
                file_config = json.load(file)
                
                # Update the default config with values from the file
                self._update_config_recursively(self.config, file_config)
                
                logger.info("Configuration loaded successfully")
                return True
        except Exception as e:
            logger.error(f"Error loading configuration: {str(e)}")
            return False
    
    def _update_config_recursively(self, target_dict, source_dict):
        """
        Recursively update a nested dictionary with values from another dictionary.
        
        Args:
            target_dict: The dictionary to update
            source_dict: The dictionary with new values
        """
        for key, value in source_dict.items():
            if key in target_dict and isinstance(target_dict[key], dict) and isinstance(value, dict):
                # Recursively update nested dictionaries
                self._update_config_recursively(target_dict[key], value)
            else:
                # Update or add the key-value pair
                target_dict[key] = value
    
    def get_config(self):
        """
        Get the complete configuration dictionary.
        
        Returns:
            dict: The complete configuration
        """
        return self.config
    
    def get_provider_config(self, provider=None):
        """
        Get configuration for a specific AI provider.
        
        Args:
            provider: Name of the provider (anthropic, gemini, etc.).
                     If None, uses the default provider.
                     
        Returns:
            dict: Provider-specific configuration
        """
        if provider is None:
            provider = self.config.get("default_provider", "anthropic")
        
        return self.config.get(provider, {})
    
    def get_api_key(self, provider=None):
        """
        Get the API key for a specific provider.
        
        Args:
            provider: Name of the provider. If None, uses the default provider.
            
        Returns:
            str: The API key from environment variable, or None if not found
        """
        provider_config = self.get_provider_config(provider)
        api_key_env = provider_config.get("api_key_env")
        
        if api_key_env:
            return os.environ.get(api_key_env)
        
        return None
    
    def get_thresholds(self):
        """
        Get the threshold configurations for security tools.
        
        Returns:
            dict: Threshold configurations
        """
        return self.config.get("thresholds", {})
    
    def get_feature_flags(self):
        """
        Get the feature flag configurations.
        
        Returns:
            dict: Feature flag configurations
        """
        return self.config.get("features", {})
    
    def get_email_config(self):
        """
        Get the email configuration.
        
        Returns:
            dict: Email configuration
        """
        return self.config.get("email", {})
    
    def save_config(self, config_path=None):
        """
        Save the current configuration to a JSON file.
        
        Args:
            config_path: Path to save the configuration. If None, uses the current path.
            
        Returns:
            bool: True if saved successfully, False otherwise
        """
        if config_path is None:
            config_path = self.config_path
        
        try:
            # Ensure the directory exists
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            
            with open(config_path, 'w') as file:
                json.dump(self.config, file, indent=2)
            
            logger.info(f"Configuration saved to {config_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving configuration: {str(e)}")
            return False
