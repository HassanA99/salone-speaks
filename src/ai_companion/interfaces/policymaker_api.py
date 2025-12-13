"""
Policymaker Dashboard API
Exposes Supabase data for policymakers to view citizen issues and statistics
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import logging

from ai_companion.modules.storage.supabase_manager import SupabaseManager

# Initialize FastAPI app
app = FastAPI(
    title="Salone Speaks Policymaker API",
    description="API for policymakers to access citizen feedback and statistics",
    version="1.0.0"
)

# Add CORS middleware for dashboard access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize logger
logger = logging.getLogger(__name__)
supabase = SupabaseManager()


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "service": "policymaker-api"}


@app.get("/api/issues")
async def get_issues(
    category: str = Query(None, description="Filter by issue category"),
    location: str = Query(None, description="Filter by location/region"),
    priority: str = Query(None, description="Filter by priority (low, medium, high)"),
    status: str = Query(None, description="Filter by status (open, in_progress, resolved)")
):
    """
    Get all citizen issues with optional filters
    
    Query Parameters:
    - category: Filter by category (e.g., 'healthcare', 'infrastructure', 'education')
    - location: Filter by location/region
    - priority: Filter by priority level
    - status: Filter by issue status
    
    Returns: List of issues with details
    """
    try:
        filters = {}
        if category:
            filters['category'] = category
        if location:
            filters['location'] = location
        if priority:
            filters['priority'] = priority
        if status:
            filters['status'] = status
        
        issues = await supabase.get_issues(filters=filters)
        return {
            "success": True,
            "data": issues,
            "count": len(issues)
        }
    except Exception as e:
        logger.error(f"Error fetching issues: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/statistics")
async def get_statistics():
    """
    Get aggregated statistics about all citizen issues
    
    Returns statistics including:
    - Total issues count
    - Issues by category
    - Issues by priority
    - Issues by status
    - Average response time
    """
    try:
        stats = await supabase.get_issue_statistics()
        return {
            "success": True,
            "data": stats
        }
    except Exception as e:
        logger.error(f"Error fetching statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/issues/{issue_id}")
async def get_issue_detail(issue_id: str):
    """
    Get details of a specific issue
    
    Returns: Issue with all metadata and responses
    """
    try:
        issues = await supabase.get_issues(filters={"id": issue_id})
        if not issues:
            raise HTTPException(status_code=404, detail="Issue not found")
        return {
            "success": True,
            "data": issues[0]
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching issue {issue_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/issues/{issue_id}/respond")
async def add_policymaker_response(
    issue_id: str,
    responder_id: str = Query(..., description="ID of the responding policymaker"),
    response_text: str = Query(..., description="Response message from policymaker")
):
    """
    Add a policymaker response to a citizen issue
    
    Parameters:
    - issue_id: ID of the issue
    - responder_id: ID of the policymaker responding
    - response_text: The response message
    
    Returns: Updated issue with response
    """
    try:
        result = await supabase.add_response(
            issue_id=issue_id,
            responder_id=responder_id,
            response_text=response_text
        )
        return {
            "success": True,
            "message": "Response added successfully",
            "data": result
        }
    except Exception as e:
        logger.error(f"Error adding response to issue {issue_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/issues/{issue_id}/status")
async def update_issue_status(
    issue_id: str,
    new_status: str = Query(..., description="New status (open, in_progress, resolved)")
):
    """
    Update the status of a citizen issue
    
    Parameters:
    - issue_id: ID of the issue
    - new_status: New status value
    
    Returns: Updated issue
    """
    try:
        result = await supabase.update_issue_status(
            issue_id=issue_id,
            new_status=new_status
        )
        return {
            "success": True,
            "message": "Status updated successfully",
            "data": result
        }
    except Exception as e:
        logger.error(f"Error updating issue {issue_id} status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/categories")
async def get_categories():
    """
    Get all available issue categories
    
    Returns: List of category names
    """
    try:
        # Categories are predefined in the schema
        categories = [
            "healthcare",
            "infrastructure",
            "education",
            "water_sanitation",
            "electricity",
            "agriculture",
            "security",
            "governance",
            "other"
        ]
        return {
            "success": True,
            "data": categories
        }
    except Exception as e:
        logger.error(f"Error fetching categories: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/regions")
async def get_regions():
    """
    Get all regions/locations in Sierra Leone
    
    Returns: List of region names
    """
    try:
        # Sierra Leone regions
        regions = [
            "Western Area",
            "Northern Province",
            "Southern Province",
            "Eastern Province"
        ]
        return {
            "success": True,
            "data": regions
        }
    except Exception as e:
        logger.error(f"Error fetching regions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8081)
