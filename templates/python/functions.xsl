<xsl:stylesheet version="3.0"
  xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
  xmlns:xs="http://www.w3.org/2001/XMLSchema"
  xmlns:map="http://www.w3.org/2005/xpath-functions/map"
  xmlns:array="http://www.w3.org/2005/xpath-functions/array"
  xmlns:kmd="http://kurento.org/kmd"
  expand-text="yes">

<!-- ============================================================
     Python-specific type conversion function
     ============================================================ -->
<xsl:function name="kmd:pytype" as="xs:string">
  <xsl:param name="type" as="xs:string"/>
  <xsl:choose>
    <xsl:when test="$type = 'String'">str</xsl:when>
    <xsl:when test="$type = 'boolean'">bool</xsl:when>
    <xsl:when test="$type = 'int'">int</xsl:when>
    <xsl:when test="$type = 'int64'">int</xsl:when>
    <xsl:when test="$type = 'float'">float</xsl:when>
    <xsl:when test="$type = 'double'">float</xsl:when>
    <xsl:when test="$type = 'void'">None</xsl:when>
    <xsl:when test="ends-with($type, '[]')">
      <xsl:value-of select="'list[' || kmd:pytype(substring($type, 1, string-length($type) - 2)) || ']'"/>
    </xsl:when>
    <xsl:when test="contains($type, '&lt;&gt;')">dict</xsl:when>
    <xsl:otherwise><xsl:value-of select="$type"/></xsl:otherwise>
  </xsl:choose>
</xsl:function>

<!-- ============================================================
     docstring rendering function
     ============================================================ -->
<xsl:function name="kmd:docstring" as="xs:string">
  <xsl:param name="doc" as="xs:string"/>
  <xsl:param name="indent" as="xs:string"/>
  <xsl:choose>
    <xsl:when test="$doc = ''"><xsl:value-of select="''"/></xsl:when>
    <xsl:when test="contains($doc, '&#xA;')">
      <xsl:value-of select="$indent || '&quot;&quot;&quot;' || $doc || '&#xA;' || $indent || '&quot;&quot;&quot;&#xA;'"/>
    </xsl:when>
    <xsl:otherwise>
      <xsl:value-of select="$indent || '&quot;&quot;&quot;' || $doc || '&quot;&quot;&quot;&#xA;'"/>
    </xsl:otherwise>
  </xsl:choose>
</xsl:function>

<!-- ============================================================
     REGISTER property Python type (remoteClass ref -> str)
     ============================================================ -->
<xsl:function name="kmd:reg_prop_type" as="xs:string">
  <xsl:param name="type" as="xs:string"/>
  <xsl:param name="remote_names" as="xs:string*"/>
  <xsl:choose>
    <xsl:when test="kmd:is_remote_class($type, $remote_names)">str</xsl:when>
    <xsl:otherwise><xsl:value-of select="kmd:pytype($type)"/></xsl:otherwise>
  </xsl:choose>
</xsl:function>

<!-- ============================================================
     Type membership checks (local module)
     ============================================================ -->
<xsl:function name="kmd:is_local_enum" as="xs:boolean">
  <xsl:param name="type" as="xs:string"/>
  <xsl:param name="enum_names" as="xs:string*"/>
  <xsl:sequence select="kmd:base_type($type) = $enum_names"/>
</xsl:function>

<xsl:function name="kmd:is_local_register" as="xs:boolean">
  <xsl:param name="type" as="xs:string"/>
  <xsl:param name="register_names" as="xs:string*"/>
  <xsl:sequence select="kmd:base_type($type) = $register_names"/>
</xsl:function>

<xsl:function name="kmd:is_local_event" as="xs:boolean">
  <xsl:param name="type" as="xs:string"/>
  <xsl:param name="event_names" as="xs:string*"/>
  <xsl:sequence select="kmd:base_type($type) = $event_names"/>
</xsl:function>

<xsl:function name="kmd:is_local_remote" as="xs:boolean">
  <xsl:param name="type" as="xs:string"/>
  <xsl:param name="remote_names" as="xs:string*"/>
  <xsl:sequence select="kmd:base_type($type) = $remote_names"/>
</xsl:function>

</xsl:stylesheet>
