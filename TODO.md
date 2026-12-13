Review and refactor the imports in the current Python script.

1. Add Missing ASAP2 Object Imports
   - Scan the entire script for undefined or unresolved ASAP2 object references.
   - Import all required objects explicitly from `asap2_obj` at the top of the script.
   - This includes objects such as `b2a`, `b4`, and `b5`, as well as any other missing ASAP2 objects.
   - Verify object names against the available ASAP2 object definitions.
   - Do not introduce local placeholder variables to suppress unresolved-reference warnings.

2. Remove Unused ASAP2 Object Imports
   - Review all existing `from asap2_obj import ...` statements.
   - Remove objects that are not referenced or required anywhere in the script.
   - Preserve objects required by dynamic references or ASAP2 runtime behavior.
   - Remove duplicate imports.
   - Do not use wildcard imports.

3. Organize Imports into Logical Groups
   - Organize all imports according to their functional categories.
   - Keep objects of the same category together.
   - Use clear, concise section comments to identify each group.

   Suggested categories:
   - Standard Library
   - Third-Party Libraries
   - ASAP2 Core Objects
   - Bonds / Tranches
   - Assets / Collateral
   - Payment Rules
   - Accounts
   - Triggers / Tests
   - Fees / Expenses
   - Other ASAP2 Objects

   Only include categories that are applicable to the current script.
   Determine each object's category based on its actual ASAP2 definition
   and functionality, rather than its name alone.

4. Formatting
   - Use parenthesized multiline imports for each logical group.
   - Maintain a consistent and readable import order.
   - Keep related bonds in their natural capital structure order.
   - Keep related payment rules together in their logical waterfall order.
   - Avoid unnecessary import statements and excessive comments.

5. Validation
   - Re-scan the entire script after refactoring.
   - Ensure all required ASAP2 objects are explicitly imported.
   - Ensure no genuinely unused or duplicate ASAP2 imports remain.
   - Ensure no new unresolved references or syntax errors are introduced.

IMPORTANT:
- Only modify import statements and their associated section comments.
- Do not modify calculation logic, payment rules, waterfall logic,
  variable names, function definitions, or execution order.
- Preserve existing ASAP2 runtime behavior.
- Apply the changes directly to the current script.
- Provide a brief summary of added imports, removed imports,
  reorganized categories, and any unresolved references.
